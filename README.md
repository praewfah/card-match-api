
# Card Match Game API (FastAPI + PostgreSQL)

A ready-to-run FastAPI project for a card-matching game with anti-cheat server-side deck randomization (HMAC-signed), last-score tracking per device, and a Top 3 leaderboard.

## Features
- Server-side **random deck** generation (option to plug external random API)
- **HMAC-signed** deck token (prevents tampering)
- Store **last score per device** (+ capture client IP)
- **Top 3** leaderboard endpoint
- Async SQLAlchemy + PostgreSQL
- Docker & docker-compose for local development

## Endpoints
- `POST /game/start` – start a game and get a randomized deck + deck_token
- `GET /game/reveal` – reveal a card at a specific position (validates deck_token)
- `POST /score/submit` – submit score (validates deck_token)
- `GET /score/last?device_id=...` – get last score for a device
- `GET /leaderboard/top3` – get top 3 scores

## Quick Start (Docker)
```bash
cp .env.example .env
# (optional) edit .env values

docker compose up --build
# API available at http://localhost:8000
# Docs: http://localhost:8000/docs
```

## Quick Start (Local)
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# set environment variables
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/carddb"
export SECRET_KEY="$(python - <<'PY'
import secrets; print(secrets.token_hex(32))
PY)"
export DECK_EXPIRES_MIN=10

# run Postgres (via Docker) if needed
docker run -e POSTGRES_PASSWORD=postgres -e POSTGRES_USER=postgres -e POSTGRES_DB=carddb -p 5432:5432 -d postgres:16

uvicorn app.main:app --reload
```

## Environment
Create `.env` or export env vars:
```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/carddb
SECRET_KEY=change-me-long-random
DECK_EXPIRES_MIN=10
```

## Project Structure
```
card-match-api/
├─ app/
│  ├─ __init__.py
│  ├─ main.py            # FastAPI app initialization
│  ├─ db.py              # Async engine & session
│  ├─ models.py          # SQLAlchemy models
│  ├─ schemas.py         # Pydantic schemas
│  ├─ security.py        # HMAC sign/verify
│  ├─ utils.py           # random deck, client IP
│  ├─ routes/
│  │  ├─ __init__.py
│  │  └─ game.py         # API endpoints (game, score, leaderboard)
│  └─ services/
│     ├─ __init__.py
│     └─ game_service.py # Business logic (game, score, leaderboard)
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
├─ .env.example
└─ README.md
```

## Notes
- For production, prefer **Alembic** for migrations instead of auto `create_all`.
- Add **rate limiting** / **replay protection** (e.g., Redis) for higher traffic.

Ready to launch:
- FastAPI + PostgreSQL (async SQLAlchemy)
- โครงสร้างไฟล์แยกชัดเจนตามรูปแบบ models / routes / services / utils
- กันโกงด้วย HMAC deck_token และสุ่มไพ่ฝั่งเซิร์ฟเวอร์
- Endpoint ครบ: /game/start, /game/reveal, /score/submit, /score/last, /leaderboard/top3
- Dockerfile + docker-compose.yml
- requirements.txt, .env.example, README.md พร้อมคำสั่งใช้งาน

Start Docker:
- แตกไฟล์ แล้วคัดลอก .env.example เป็น .env
- รัน docker compose up --build
- เปิด API: http://localhost:8000 (เอกสาร Swagger: /docs)