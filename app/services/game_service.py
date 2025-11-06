from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta

from fastapi import HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Base, Player, Score, Game
from ..security import sign_deck, verify_deck_token
from ..utils import fetch_random_deck, get_client_ip


async def ensure_schema_created(db_engine) -> None:
    async with db_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def start_game(
    *,
    db: AsyncSession,
    request: Request,
    device_id: str,
    num_pairs: int,
):
    deck = fetch_random_deck(num_pairs)

    ip = get_client_ip(request)
    player = await db.scalar(select(Player).where(Player.device_id == device_id))
    if not player:
        player = Player(device_id=device_id, last_ip=ip)
        db.add(player)
    else:
        player.last_ip = ip

    game_id = str(uuid.uuid4())
    expires_at = datetime.utcnow() + timedelta(minutes=10)
    deck_token = sign_deck(deck, game_id, expires_at)

    game = Game(
        id=uuid.UUID(game_id),
        deck_json=json.dumps(deck),
        deck_token=deck_token,
        expires_at=expires_at
    )
    db.add(game)
    await db.commit()

    return {
        "game_id": game_id,
        "total_cards": len(deck),
        "deck_token": deck_token,
        "expires_at": expires_at.isoformat()
    }


async def submit_score(
    *,
    db: AsyncSession,
    request: Request,
    device_id: str,
    game_id: str,
    score: int,
    deck_token: str,
):
    try:
        data = verify_deck_token(deck_token)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if data.get("gid") != game_id:
        raise HTTPException(status_code=400, detail="Game/token mismatch")

    game = await db.scalar(select(Game).where(Game.id == uuid.UUID(game_id)))
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    if game.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Game expired")

    ip = get_client_ip(request)
    player = await db.scalar(select(Player).where(Player.device_id == device_id))
    if not player:
        player = Player(device_id=device_id, last_ip=ip)
        db.add(player)
        await db.flush()
    else:
        player.last_ip = ip

    s = Score(player_id=player.id, score=score)
    db.add(s)
    await db.commit()
    return {"ok": True}


async def last_score(*, db: AsyncSession, device_id: str):
    player = await db.scalar(select(Player).where(Player.device_id == device_id))
    if not player:
        return {
            "device_id": device_id,
            "last_score": None,
            "updated_at": None,
        }

    last_s = await db.scalar(
        select(Score).where(Score.player_id == player.id).order_by(Score.created_at.desc()).limit(1)
    )
    if not last_s:
        return {
            "device_id": device_id,
            "last_score": None,
            "updated_at": None,
        }

    return {
        "device_id": device_id,
        "last_score": last_s.score,
        "updated_at": last_s.created_at,
    }


async def top3(*, db: AsyncSession):
    from sqlalchemy import select

    q = (
        select(Player.device_id, Score.score, Score.created_at)
        .join(Score, Score.player_id == Player.id)
        .order_by(Score.score.desc(), Score.created_at.asc())
        .limit(3)
    )
    rows = (await db.execute(q)).all()
    return [
        {"device_id": r[0], "score": r[1], "created_at": r[2]}
        for r in rows
    ]


async def reveal_card(
    *,
    db: AsyncSession,
    game_id: str,
    position: int,
    deck_token: str,
):
    """
    เปิดไพ่จากตำแหน่งที่ระบุ (โดยไม่ส่งไพ่ทั้งหมด)
    """
    # ✅ ตรวจ token ก่อน (กันการแก้ไข)
    try:
        payload = verify_deck_token(deck_token)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if payload.get("gid") != game_id:
        raise HTTPException(status_code=400, detail="Invalid game_id or token")

    # ✅ ตรวจเกมมีอยู่จริง
    game = await db.scalar(select(Game).where(Game.id == uuid.UUID(game_id)))
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    # ✅ ตรวจหมดอายุ
    if game.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Game expired")

    # ✅ โหลด deck แล้วดูว่า position ถูกไหม
    deck = json.loads(game.deck_json)
    if position < 0 or position >= len(deck):
        raise HTTPException(status_code=400, detail="Invalid position")

    card_value = deck[position]

    # (สามารถบันทึก log การเปิดไพ่ได้ที่นี่ เช่น table reveal_logs)

    return {
        "position": position,
        "card_value": card_value,
    }


