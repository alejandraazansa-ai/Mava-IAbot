import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Mava-bot")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEFAULT_TIMEFRAME = os.getenv("DEFAULT_TIMEFRAME", "1m")
PAPER_BALANCE = float(os.getenv("PAPER_BALANCE", "1000.0"))
