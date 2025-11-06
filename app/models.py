
from datetime import datetime
import uuid
from typing import List, Optional

from sqlalchemy import Integer, String, Text, ForeignKey, CheckConstraint, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Player(Base):
    __tablename__ = "players"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    device_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    last_ip: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(server_default=text("NOW()"))
    scores: Mapped[List["Score"]] = relationship(back_populates="player")

class Score(Base):
    __tablename__ = "scores"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"), nullable=False, index=True)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=text("NOW()"))
    __table_args__ = (CheckConstraint("score >= 0", name="score_non_negative"),)
    player: Mapped[Player] = relationship(back_populates="scores")

class Game(Base):
    __tablename__ = "games"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    deck_json: Mapped[str] = mapped_column(Text, nullable=False)
    deck_token: Mapped[str] = mapped_column(Text, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=text("NOW()"))
