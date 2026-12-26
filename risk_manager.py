class RiskManager:
    def __init__(self, max_risk_pct: float = 0.02, max_daily_losses: int = 3):
        self.max_risk_pct = max_risk_pct
        self.max_daily_losses = max_daily_losses
        self.consecutive_losses = 0

    def can_trade(self, balance: float, stake: float) -> tuple[bool, str]:
        if self.consecutive_losses >= self.max_daily_losses:
            return False, "Límite de pérdidas consecutivas alcanzado"
        if stake > balance * self.max_risk_pct:
            return False, "Monto supera el riesgo máximo permitido"
        return True, "OK"

    def record_result(self, won: bool) -> None:
        self.consecutive_losses = 0 if won else self.consecutive_losses + 1
