import time
from typing import List, Dict, Any
from logger import get_logger
from paper_broker import PaperBroker
from risk_manager import RiskManager

log = get_logger("engine")

class BotEngine:
    def __init__(self, balance: float = 1000.0, broker: PaperBroker | None = None):
        self.broker = broker or PaperBroker(balance=balance)
        self.risk = RiskManager()

    def analyze_candles(self, candles: List[Dict[str, Any]]) -> str:
        if len(candles) < 2:
            return "HOLD"
        last = candles[-1]["close"]
        prev = candles[-2]["close"]
        if last > prev:
            return "CALL"
        if last < prev:
            return "PUT"
        return "HOLD"

    def run_tick(self, asset: str, candles: List[Dict[str, Any]], stake: float = 10.0, expiry_sec: int = 60) -> Dict[str, Any]:
        if candles:
            last_candle = candles[-1]
            timestamp = last_candle.get("timestamp")
            if timestamp is None:
                market_time = int(time.time())
            else:
                market_time = int(timestamp / 1000) if timestamp > 10_000_000_000 else timestamp
            settled = self.broker.settle_expired(
                last_candle["close"], market_time, asset=asset
            )
            for order in settled:
                if order["status"] in {"win", "loss"}:
                    self.risk.record_result(order["status"] == "win")

        signal = self.analyze_candles(candles)
        if signal == "HOLD":
            return {"signal": "HOLD", "executed": False}

        allowed, reason = self.risk.can_trade(self.broker.balance, stake)
        if not allowed:
            log.warning("Bloqueado por riesgo: %s", reason)
            return {"signal": signal, "executed": False, "reason": reason}

        result = self.broker.place_order(
            asset, signal, stake, expiry_sec, entry_price=candles[-1]["close"]
        )
        log.info("Orden simulada: %s", result)
        return {"signal": signal, "executed": True, "result": result}
