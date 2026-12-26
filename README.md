# Mava-IAbot

FastAPI paper-trading API. `POST /tick` and `GET /health` remain available;
`GET /` reports the service/version and links to `/health` and `/docs`.
`GET /history` reports orders, outcomes, effectiveness, and the current paper
balance.

## Configuration

- `DATABASE_URL`: PostgreSQL connection URL. Configure this with a managed,
  persistent database (for example, Render PostgreSQL) to retain orders and
  balance across restarts. When omitted, storage is in-memory and is intended
  only for local development and tests.
- `DATABASE_CONNECT_TIMEOUT`: PostgreSQL connection timeout in seconds
  (default `5`), to bound cold-start connection attempts.
- `CORS_ORIGINS`: comma-separated frontend origins. It defaults to `*` with
  credentials disabled; set explicit origins in production.
- `PAPER_BALANCE`: initial account balance when the persistent account is
  first created (default `1000.0`).
- `PAPER_PAYOUT_RATE`: net win return as a fraction of stake (default `0.8`).
- `APP_NAME` and `APP_VERSION`: service metadata.

Orders settle when a later `/tick` supplies a candle timestamp at or past the
expiry (Unix seconds or milliseconds); candles without timestamps use server
time. A CALL wins when the closing price exceeds its entry price, a PUT wins
when it is lower, and equal prices are draws. Wins add `stake * payout rate`,
losses deduct the stake, and draws do not change the balance.

Run the fast unit tests with `python -m unittest discover -s tests`.
