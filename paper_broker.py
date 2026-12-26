import time
import uuid
import math
from typing import Dict, Any
from broker_interface import BrokerInterface
from order_repository import InMemoryOrderRepository, OrderRepository

class PaperBroker(BrokerInterface):
    def __init__(
        self,
        balance: float = 1000.0,
        payout_rate: float = 0.8,
        repository: OrderRepository | None = None,
    ):
        if not 0 <= payout_rate <= 1:
            raise ValueError("payout_rate debe estar entre 0 y 1")
        self.payout_rate = payout_rate
        self.repository = repository if repository is not None else InMemoryOrderRepository()
        self.repository.initialize_balance(balance)
        state = self.repository.load_state()
        self.balance = float(state["balance"])
        self.orders = state["orders"]

    def place_order(
        self,
        asset: str,
        direction: str,
        amount: float,
        expiry_sec: int,
        entry_price: float | None = None,
        now: int | None = None,
    ) -> Dict[str, Any]:
        if amount <= 0 or amount > self.balance:
            return {"ok": False, "error": "Saldo insuficiente o monto inválido"}
        if expiry_sec <= 0:
            return {"ok": False, "error": "La expiración debe ser positiva"}
        direction = direction.upper()
        if direction not in {"CALL", "PUT"}:
            return {"ok": False, "error": "Dirección inválida"}
        if entry_price is not None and not math.isfinite(entry_price):
            return {"ok": False, "error": "Precio de entrada inválido"}

        timestamp = int(time.time()) if now is None else now
        order = {
            "id": str(uuid.uuid4())[:8],
            "asset": asset,
            "direction": direction,
            "amount": amount,
            "expiry_sec": expiry_sec,
            "timestamp": timestamp,
            "expires_at": timestamp + expiry_sec,
            "entry_price": entry_price,
            "status": "pending",
            "exit_price": None,
            "profit": None,
            "balance_after": None,
            "mode": "paper",
        }
        self.repository.save_order(order)
        self.orders.append(order)
        return {"ok": True, "order": order, "balance": self.balance}

    def settle_expired(
        self,
        current_price: float,
        now: int | None = None,
        asset: str | None = None,
    ) -> list[dict[str, Any]]:
        timestamp = int(time.time()) if now is None else now
        settled = []
        for order in self.orders:
            if (
                order["status"] != "pending"
                or order["entry_price"] is None
                or order["expires_at"] > timestamp
                or (asset is not None and order["asset"] != asset)
            ):
                continue
            if order["direction"] == "CALL":
                status = "win" if current_price > order["entry_price"] else (
                    "loss" if current_price < order["entry_price"] else "draw"
                )
            else:
                status = "win" if current_price < order["entry_price"] else (
                    "loss" if current_price > order["entry_price"] else "draw"
                )
            profit = (
                order["amount"] * self.payout_rate
                if status == "win"
                else -order["amount"] if status == "loss" else 0.0
            )
            self.balance = self.repository.settle_order(
                order["id"], status, current_price, profit
            )
            order.update(
                status=status,
                exit_price=current_price,
                profit=profit,
                balance_after=self.balance,
            )
            settled.append(order.copy())
        return settled

    def summary(self) -> dict[str, Any]:
        wins = sum(order["status"] == "win" for order in self.orders)
        losses = sum(order["status"] == "loss" for order in self.orders)
        draws = sum(order["status"] == "draw" for order in self.orders)
        resolved = wins + losses
        return {
            "balance": self.balance,
            "total_orders": len(self.orders),
            "pending": sum(order["status"] == "pending" for order in self.orders),
            "wins": wins,
            "losses": losses,
            "draws": draws,
            "effectiveness_pct": round(wins / resolved * 100, 2) if resolved else 0.0,
            "orders": [order.copy() for order in self.orders],
        }
