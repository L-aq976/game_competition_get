from datetime import datetime

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.db.session import get_db
from app.models.match import Match
from app.models.news import News


templates = Jinja2Templates(directory="templates")
templates.env.globals["web_auto_refresh_seconds"] = settings.web_auto_refresh_seconds
router = APIRouter(tags=["web"])


@router.get("/")
def index(request: Request, db: Session = Depends(get_db)):
    now = datetime.utcnow()
    focus_matches: dict[str, list[Match]] = {}
    for game in ("hok", "valorant"):
        live_matches = db.scalars(
            select(Match)
            .options(joinedload(Match.team_a), joinedload(Match.team_b))
            .where(Match.game == game, Match.status == "live")
            .order_by(Match.start_time.asc())
            .limit(2)
        ).all()

        if live_matches:
            if len(live_matches) < 2:
                exist_ids = [m.id for m in live_matches]
                supplement = db.scalars(
                    select(Match)
                    .options(joinedload(Match.team_a), joinedload(Match.team_b))
                    .where(
                        Match.game == game,
                        Match.status == "scheduled",
                        Match.start_time >= now,
                        Match.id.not_in(exist_ids),
                    )
                    .order_by(Match.start_time.asc())
                    .limit(2 - len(live_matches))
                ).all()
                live_matches.extend(supplement)
            focus_matches[game] = live_matches
            continue

        upcoming_matches = db.scalars(
            select(Match)
            .options(joinedload(Match.team_a), joinedload(Match.team_b))
            .where(Match.game == game, Match.status == "scheduled", Match.start_time >= now)
            .order_by(Match.start_time.asc())
            .limit(2)
        ).all()

        if upcoming_matches:
            focus_matches[game] = upcoming_matches
            continue

        latest_finished = db.scalars(
            select(Match)
            .options(joinedload(Match.team_a), joinedload(Match.team_b))
            .where(Match.game == game, Match.start_time < now)
            .order_by(Match.start_time.desc())
            .limit(2)
        ).all()
        focus_matches[game] = latest_finished

    latest_news = db.scalars(
        select(News).order_by(News.published_at.desc(), News.id.desc()).limit(10)
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "focus_matches": focus_matches,
            "news_list": latest_news,
        },
    )


@router.get("/matches")
def matches_page(request: Request, db: Session = Depends(get_db)):
    now = datetime.utcnow()
    grouped_matches: dict[str, list[Match]] = {}

    for game in ("hok", "valorant"):
        live_matches = db.scalars(
            select(Match)
            .options(joinedload(Match.team_a), joinedload(Match.team_b))
            .where(Match.game == game, Match.status == "live")
            .order_by(Match.start_time.desc())
            .limit(2)
        ).all()

        upcoming_matches = db.scalars(
            select(Match)
            .options(joinedload(Match.team_a), joinedload(Match.team_b))
            .where(Match.game == game, Match.status == "scheduled", Match.start_time >= now)
            .order_by(Match.start_time.asc())
            .limit(3)
        ).all()

        recent_finished_matches = db.scalars(
            select(Match)
            .options(joinedload(Match.team_a), joinedload(Match.team_b))
            .where(Match.game == game, Match.start_time <= now, Match.status.not_in(["live", "scheduled"]))
            .order_by(Match.start_time.desc())
            .limit(3)
        ).all()

        grouped_matches[game] = (live_matches + upcoming_matches + recent_finished_matches)[:8]

    return templates.TemplateResponse(
        request=request,
        name="matches.html",
        context={"grouped_matches": grouped_matches},
    )


@router.get("/news")
def news_page(request: Request, db: Session = Depends(get_db)):
    data = db.scalars(
        select(News).order_by(News.published_at.desc(), News.id.desc()).limit(100)
    ).all()
    latest_sync = db.scalar(select(func.max(News.created_at)))
    return templates.TemplateResponse(
        request=request,
        name="news.html",
        context={"news_list": data, "latest_sync": latest_sync},
    )
