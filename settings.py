import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Mava-bot")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEFAULT_TIMEFRAME = os.getenv("DEFAULT_TIMEFRAME", "1m")
PAPER_BALANCE = float(os.getenv("PAPER_BALANCE", "1000.0"))
PAPER_PAYOUT_RATE = float(os.getenv("PAPER_PAYOUT_RATE", "0.8"))
DATABASE_URL = os.getenv("DATABASE_URL")
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    if origin.strip()
]
DATABASE_CONNECT_TIMEOUT = int(os.getenv("DATABASE_CONNECT_TIMEOUT", "5"))
