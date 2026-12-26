from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
from engine import BotEngine
from settings import APP_NAME, PAPER_BALANCE

app = FastAPI(title=APP_NAME)
engine = BotEngine(balance=PAPER_BALANCE)

class TickRequest(BaseModel):
    asset: str = "OTC_EURUSD"
    candles: List[Dict[str, float]]
    stake: float = 10.0
    expiry_sec: int = 60

@app.get("/health")
def health():
    return {"status": "ok", "app": APP_NAME, "balance": engine.broker.balance}

@app.post("/tick")
def tick(req: TickRequest):
    return engine.run_tick(req.asset, req.candles, req.stake, req.expiry_sec)
