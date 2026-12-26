import unittest

from engine import BotEngine
from order_repository import InMemoryOrderRepository
from paper_broker import PaperBroker


class BotEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = BotEngine(balance=1000)

    def test_hold_with_insufficient_candles(self):
        self.assertEqual(
            self.engine.run_tick("EURUSD", [{"close": 1.0}]),
            {"signal": "HOLD", "executed": False},
        )

    def test_call_when_close_rises(self):
        result = self.engine.run_tick(
            "EURUSD", [{"close": 1.0}, {"close": 1.1}]
        )
        self.assertEqual(result["signal"], "CALL")
        self.assertTrue(result["executed"])
        self.assertEqual(result["result"]["order"]["entry_price"], 1.1)

    def test_put_when_close_falls(self):
        result = self.engine.run_tick(
            "EURUSD", [{"close": 1.1}, {"close": 1.0}]
        )
        self.assertEqual(result["signal"], "PUT")
        self.assertTrue(result["executed"])

    def test_expiration_settlement_updates_balance_and_stats(self):
        repository = InMemoryOrderRepository()
        broker = PaperBroker(balance=1000, payout_rate=0.8, repository=repository)
        broker.place_order("EURUSD", "CALL", 10, 60, entry_price=1.0, now=100)
        broker.place_order("EURUSD", "PUT", 10, 60, entry_price=1.0, now=100)

        broker.settle_expired(current_price=1.1, now=160)
        summary = broker.summary()

        self.assertEqual(summary["balance"], 998)
        self.assertEqual((summary["wins"], summary["losses"]), (1, 1))
        self.assertEqual(summary["effectiveness_pct"], 50)
        self.assertEqual(summary["pending"], 0)
        self.assertEqual([order["status"] for order in summary["orders"]], ["win", "loss"])


if __name__ == "__main__":
    unittest.main()
