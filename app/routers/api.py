from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db.session import get_db
from app.models.match import Match
from app.models.news import News
from app.services.collect_runner import run_collect_once


router = APIRouter(prefix="/api", tags=["api"])


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/matches")
def list_matches(
    game: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[dict]:
    stmt = (
        select(Match)
        .options(joinedload(Match.team_a), joinedload(Match.team_b))
        .order_by(Match.start_time.desc())
        .limit(limit)
    )
    if game:
        stmt = stmt.where(Match.game == game)

    matches = db.scalars(stmt).all()
    return [
        {
            "id": m.id,
            "game": m.game,
            "event_name": m.event_name,
            "league": m.league,
            "status": m.status,
            "start_time": m.start_time.isoformat(),
            "team_a": m.team_a.name if m.team_a else None,
            "team_b": m.team_b.name if m.team_b else None,
            "score_a": m.score_a,
            "score_b": m.score_b,
            "source_url": m.source_url,
        }
        for m in matches
    ]


@router.get("/news")
def list_news(
    game: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[dict]:
    stmt = select(News).order_by(News.published_at.desc(), News.id.desc()).limit(limit)
    if game:
        stmt = stmt.where(News.game == game)

    items = db.scalars(stmt).all()
    return [
        {
            "id": n.id,
            "game": n.game,
            "title": n.title,
            "summary": n.summary,
            "source": n.source,
            "url": n.url,
            "published_at": n.published_at.isoformat() if n.published_at else None,
        }
        for n in items
    ]


@router.post("/collect-now")
def collect_now(
    game: str = Query(default="all", pattern="^(all|hok|valorant)$"),
    include_news: bool = Query(default=True),
    db: Session = Depends(get_db),
) -> dict:
    return run_collect_once(db, game=game, include_news=include_news)
