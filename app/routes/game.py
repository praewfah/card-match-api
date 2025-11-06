from __future__ import annotations

import os
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from dotenv import load_dotenv

from ..db import SessionLocal
from ..schemas import (
    StartGameIn, StartGameOut, SubmitScoreIn,
    LastScoreOut, LeaderOutItem, RevealCardOut,
)
from ..services.game_service import (
    start_game as start_game_service,
    submit_score as submit_score_service,
    last_score as last_score_service,
    top3 as top3_service,
    reveal_card as reveal_card_service,
)

router = APIRouter()


async def get_db() -> AsyncSession:
    async with SessionLocal() as session:
        yield session


@router.post("/game/start", response_model=StartGameOut)
async def start_game_endpoint(body: StartGameIn, request: Request, db: AsyncSession = Depends(get_db)):
    result = await start_game_service(
        db=db,
        request=request,
        device_id=body.device_id,
        num_pairs=body.num_pairs,
    )
    return StartGameOut(**result)


@router.post("/score/submit")
async def submit_score_endpoint(body: SubmitScoreIn, request: Request, db: AsyncSession = Depends(get_db)):
    return await submit_score_service(
        db=db,
        request=request,
        device_id=body.device_id,
        game_id=body.game_id,
        score=body.score,
        deck_token=body.deck_token,
    )


@router.get("/score/last", response_model=LastScoreOut)
async def last_score_endpoint(device_id: str, db: AsyncSession = Depends(get_db)):
    result = await last_score_service(db=db, device_id=device_id)
    return LastScoreOut(**result)


@router.get("/leaderboard/top3", response_model=list[LeaderOutItem])
async def top3_endpoint(db: AsyncSession = Depends(get_db)):
    rows = await top3_service(db=db)
    return [LeaderOutItem(**r) for r in rows]


@router.get("/game/reveal", response_model=RevealCardOut)
async def reveal_card_endpoint(
    game_id: str = Query(...),
    position: int = Query(..., ge=0),
    deck_token: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    เปิดไพ่จากตำแหน่งที่ระบุ (โดยไม่ส่งไพ่ทั้งหมด)
    """
    result = await reveal_card_service(
        db=db,
        game_id=game_id,
        position=position,
        deck_token=deck_token,
    )
    return RevealCardOut(**result)


