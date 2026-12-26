from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from typing import List
from engine import BotEngine
from order_repository import InMemoryOrderRepository, PostgresOrderRepository
from paper_broker import PaperBroker
from settings import (
    APP_NAME,
    APP_VERSION,
    CORS_ORIGINS,
    DATABASE_CONNECT_TIMEOUT,
    DATABASE_URL,
    PAPER_BALANCE,
    PAPER_PAYOUT_RATE,
)


class Candle(BaseModel):
    model_config = ConfigDict(extra="ignore")

    open: float
    high: float
    low: float
    close: float
    timestamp: int | None = None
    volume: float | None = None


class TickRequest(BaseModel):
    asset: str = "OTC_EURUSD"
    candles: List[Candle]
    stake: float = 10.0
    expiry_sec: int = Field(default=60, gt=0)


repository = (
    PostgresOrderRepository(DATABASE_URL, DATABASE_CONNECT_TIMEOUT)
    if DATABASE_URL
    else InMemoryOrderRepository()
)
engine = BotEngine(
    broker=PaperBroker(
        balance=PAPER_BALANCE,
        payout_rate=PAPER_PAYOUT_RATE,
        repository=repository,
    )
)

app = FastAPI(title=APP_NAME, version=APP_VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "status": "ok",
        "app": APP_NAME,
        "version": APP_VERSION,
        "links": {"health": "/health", "docs": "/docs"},
    }

@app.get("/health")
def health():
    return {"status": "ok", "app": APP_NAME, "balance": engine.broker.balance}

@app.post("/tick")
def tick(req: TickRequest):
    candles = [candle.model_dump(exclude_none=True) for candle in req.candles]
    return engine.run_tick(req.asset, candles, req.stake, req.expiry_sec)


@app.get("/history")
def history():
    return engine.broker.summary()
