from typing import Any, Protocol


class OrderRepository(Protocol):
    def initialize_balance(self, initial_balance: float) -> None: ...

    def load_state(self) -> dict[str, Any]: ...

    def save_order(self, order: dict[str, Any]) -> None: ...

    def settle_order(
        self,
        order_id: str,
        status: str,
        exit_price: float,
        profit: float,
    ) -> float: ...


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self.balance: float | None = None
        self.orders: list[dict[str, Any]] = []

    def initialize_balance(self, initial_balance: float) -> None:
        if self.balance is None:
            self.balance = initial_balance

    def load_state(self) -> dict[str, Any]:
        return {
            "balance": self.balance,
            "orders": [order.copy() for order in self.orders],
        }

    def save_order(self, order: dict[str, Any]) -> None:
        self.orders.append(order.copy())

    def settle_order(
        self,
        order_id: str,
        status: str,
        exit_price: float,
        profit: float,
    ) -> float:
        if self.balance is None:
            raise RuntimeError("El balance no ha sido inicializado")
        order = next(order for order in self.orders if order["id"] == order_id)
        if order["status"] == "pending":
            self.balance += profit
            order.update(
                status=status,
                exit_price=exit_price,
                profit=profit,
                balance_after=self.balance,
            )
        return self.balance


class PostgresOrderRepository:
    def __init__(self, database_url: str, connect_timeout: int = 5) -> None:
        self.database_url = database_url
        self.connect_timeout = connect_timeout

    def _connect(self):
        import psycopg
        from psycopg.rows import dict_row

        return psycopg.connect(
            self.database_url,
            connect_timeout=self.connect_timeout,
            row_factory=dict_row,
        )

    def initialize_balance(self, initial_balance: float) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS paper_account (
                    id SMALLINT PRIMARY KEY CHECK (id = 1),
                    balance DOUBLE PRECISION NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS paper_orders (
                    id TEXT PRIMARY KEY,
                    asset TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    amount DOUBLE PRECISION NOT NULL,
                    expiry_sec INTEGER NOT NULL,
                    timestamp BIGINT NOT NULL,
                    expires_at BIGINT NOT NULL,
                    entry_price DOUBLE PRECISION,
                    status TEXT NOT NULL,
                    exit_price DOUBLE PRECISION,
                    profit DOUBLE PRECISION,
                    balance_after DOUBLE PRECISION,
                    mode TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                INSERT INTO paper_account (id, balance) VALUES (1, %s)
                ON CONFLICT (id) DO NOTHING
                """,
                (initial_balance,),
            )

    def load_state(self) -> dict[str, Any]:
        with self._connect() as connection:
            account = connection.execute(
                "SELECT balance FROM paper_account WHERE id = 1"
            ).fetchone()
            orders = connection.execute(
                "SELECT * FROM paper_orders ORDER BY timestamp, id"
            ).fetchall()
        if account is None:
            raise RuntimeError("No se encontró el balance de PaperBroker")
        return {"balance": account["balance"], "orders": orders}

    def save_order(self, order: dict[str, Any]) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO paper_orders (
                    id, asset, direction, amount, expiry_sec, timestamp,
                    expires_at, entry_price, status, exit_price, profit,
                    balance_after, mode
                ) VALUES (
                    %(id)s, %(asset)s, %(direction)s, %(amount)s, %(expiry_sec)s,
                    %(timestamp)s, %(expires_at)s, %(entry_price)s, %(status)s,
                    %(exit_price)s, %(profit)s, %(balance_after)s, %(mode)s
                )
                """,
                order,
            )

    def settle_order(
        self,
        order_id: str,
        status: str,
        exit_price: float,
        profit: float,
    ) -> float:
        with self._connect() as connection:
            with connection.transaction():
                account = connection.execute(
                    "SELECT balance FROM paper_account WHERE id = 1 FOR UPDATE"
                ).fetchone()
                if account is None:
                    raise RuntimeError("No se encontró el balance de PaperBroker")
                cursor = connection.execute(
                    """
                    UPDATE paper_orders
                    SET status = %s, exit_price = %s, profit = %s
                    WHERE id = %s AND status = 'pending'
                    """,
                    (status, exit_price, profit, order_id),
                )
                balance = account["balance"]
                if cursor.rowcount:
                    balance += profit
                    connection.execute(
                        "UPDATE paper_account SET balance = %s WHERE id = 1",
                        (balance,),
                    )
                    connection.execute(
                        "UPDATE paper_orders SET balance_after = %s WHERE id = %s",
                        (balance, order_id),
                    )
        return balance
