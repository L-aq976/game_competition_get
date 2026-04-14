from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Match(Base):
    __tablename__ = "match"
    __table_args__ = (
        Index(
            "ix_match_game_event_team_start",
            "game",
            "event_name",
            "team_a_id",
            "team_b_id",
            "start_time",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    game: Mapped[str] = mapped_column(String(32), index=True)
    league: Mapped[str | None] = mapped_column(String(128), nullable=True)
    event_name: Mapped[str] = mapped_column(String(256))
    status: Mapped[str] = mapped_column(String(32), default="scheduled", index=True)
    start_time: Mapped[datetime] = mapped_column(DateTime, index=True)

    team_a_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)
    team_b_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)

    score_a: Mapped[int] = mapped_column(Integer, default=0)
    score_b: Mapped[int] = mapped_column(Integer, default=0)

    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    last_synced_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    team_a = relationship("Team", foreign_keys=[team_a_id], back_populates="home_matches")
    team_b = relationship("Team", foreign_keys=[team_b_id], back_populates="away_matches")
    games = relationship("MatchGame", back_populates="match", cascade="all, delete-orphan")
