
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

class StartGameIn(BaseModel):
    device_id: str = Field(..., min_length=3, max_length=128)
    num_pairs: int = Field(8, ge=2, le=18)

class StartGameOut(BaseModel):
    game_id: str
    total_cards: int
    deck_token: str
    expires_at: str

class SubmitScoreIn(BaseModel):
    device_id: str
    game_id: str
    score: int = Field(..., ge=0)
    deck_token: str

class LastScoreOut(BaseModel):
    device_id: str
    last_score: Optional[int]
    updated_at: Optional[datetime]

class LeaderOutItem(BaseModel):
    device_id: str
    score: int
    created_at: datetime

class RevealCardOut(BaseModel):
    position: int
    card_value: int
