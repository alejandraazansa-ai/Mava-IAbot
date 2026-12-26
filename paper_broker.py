import time
import uuid
from typing import Dict, Any
from broker_interface import BrokerInterface

class PaperBroker(BrokerInterface):
    def __init__(self, balance: float = 1000.0):
        self.balance = balance
        self.orders = []

    def place_order(self, asset: str, direction: str, amount: float, expiry_sec: int) -> Dict[str, Any]:
        if amount <= 0 or amount > self.balance:
            return {"ok": False, "error": "Saldo insuficiente o monto inválido"}

        order = {
            "id": str(uuid.uuid4())[:8],
            "asset": asset,
            "direction": direction.upper(),
            "amount": amount,
            "expiry_sec": expiry_sec,
            "timestamp": int(time.time()),
            "mode": "paper",
        }
        self.orders.append(order)
        return {"ok": True, "order": order, "balance": self.balance}
