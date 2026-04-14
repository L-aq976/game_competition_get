from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class MatchGame(Base):
    __tablename__ = "match_game"

    id: Mapped[int] = mapped_column(primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("match.id"), index=True)
    map_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    winner_team_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)
    score_a: Mapped[int] = mapped_column(Integer, default=0)
    score_b: Mapped[int] = mapped_column(Integer, default=0)

    match = relationship("Match", back_populates="games")
