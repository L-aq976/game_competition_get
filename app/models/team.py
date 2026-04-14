from datetime import datetime

from sqlalchemy import DateTime, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Team(Base):
    __tablename__ = "team"
    __table_args__ = (UniqueConstraint("game", "name", name="uq_team_game_name"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    game: Mapped[str] = mapped_column(String(32), index=True)
    name: Mapped[str] = mapped_column(String(128), index=True)
    region: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    home_matches = relationship(
        "Match",
        foreign_keys="Match.team_a_id",
        back_populates="team_a",
    )
    away_matches = relationship(
        "Match",
        foreign_keys="Match.team_b_id",
        back_populates="team_b",
    )
