from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.match import Match
from app.models.news import News
from app.models.team import Team


def parse_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        return datetime.fromisoformat(value)
    return datetime.utcnow()


def get_or_create_team(
    db: Session,
    game: str,
    team_name: str | None,
    team_cache: dict[str, Team],
) -> Team | None:
    if not team_name:
        return None

    if team_name in team_cache:
        return team_cache[team_name]

    team = db.scalar(select(Team).where(Team.game == game, Team.name == team_name))
    if team:
        team_cache[team_name] = team
        return team

    team = Team(game=game, name=team_name)
    db.add(team)
    db.flush()
    team_cache[team_name] = team
    return team


def upsert_match(
    db: Session,
    game: str,
    item: dict[str, Any],
    team_cache: dict[str, Team],
    candidate_cache: dict[tuple[str, int | None, int | None], list[Match]],
) -> str:
    team_a = get_or_create_team(db, game, item.get("team_a"), team_cache)
    team_b = get_or_create_team(db, game, item.get("team_b"), team_cache)

    start_time = parse_datetime(item.get("start_time"))
    event_name = item.get("event_name", "Unknown Event")
    team_a_id = team_a.id if team_a else None
    team_b_id = team_b.id if team_b else None
    cache_key = (event_name, team_a_id, team_b_id)

    if cache_key in candidate_cache:
        candidates = candidate_cache[cache_key]
    else:
        candidates = db.scalars(
            select(Match).where(
                Match.game == game,
                Match.event_name == event_name,
                Match.team_a_id == team_a_id,
                Match.team_b_id == team_b_id,
            )
        ).all()
        candidate_cache[cache_key] = candidates

    existing = None
    for row in candidates:
        if row.start_time == start_time:
            existing = row
            break

    if existing is None:
        for row in candidates:
            # Migrate old rows that were stored with UTC offset issue (+/-8h).
            delta_seconds = abs((row.start_time - start_time).total_seconds())
            if delta_seconds == 8 * 3600:
                existing = row
                break

    if existing:
        existing.league = item.get("league")
        existing.status = item.get("status", existing.status)
        existing.start_time = start_time
        existing.score_a = int(item.get("score_a", existing.score_a))
        existing.score_b = int(item.get("score_b", existing.score_b))
        existing.source_url = item.get("source_url")
        existing.last_synced_at = datetime.utcnow()
        return "updated"

    new_match = Match(
        game=game,
        league=item.get("league"),
        event_name=event_name,
        status=item.get("status", "scheduled"),
        start_time=start_time,
        team_a_id=team_a_id,
        team_b_id=team_b_id,
        score_a=int(item.get("score_a", 0)),
        score_b=int(item.get("score_b", 0)),
        source_url=item.get("source_url"),
        last_synced_at=datetime.utcnow(),
    )
    db.add(new_match)
    db.flush()
    candidates.append(new_match)
    return "created"


def upsert_news(db: Session, game: str, item: dict[str, Any]) -> str:
    url = item.get("url")
    if not url:
        return "skipped"

    existing = db.scalar(select(News).where(News.url == url))
    if existing:
        existing.title = item.get("title", existing.title)
        existing.summary = item.get("summary")
        existing.source = item.get("source", existing.source)
        existing.published_at = parse_datetime(item.get("published_at"))
        return "updated"

    db.add(
        News(
            game=game,
            title=item.get("title", "Untitled"),
            summary=item.get("summary"),
            source=item.get("source", "unknown"),
            url=url,
            published_at=parse_datetime(item.get("published_at")),
        )
    )
    return "created"


def ingest_matches(db: Session, game: str, items: list[dict[str, Any]]) -> dict[str, int]:
    created = 0
    updated = 0
    team_cache: dict[str, Team] = {}
    candidate_cache: dict[tuple[str, int | None, int | None], list[Match]] = {}

    for item in items:
        result = upsert_match(db, game, item, team_cache, candidate_cache)
        if result == "created":
            created += 1
        elif result == "updated":
            updated += 1

    return {"created": created, "updated": updated, "received": len(items)}


def ingest_news(db: Session, game: str, items: list[dict[str, Any]]) -> dict[str, int]:
    created = 0
    updated = 0
    skipped = 0

    for item in items:
        result = upsert_news(db, game, item)
        if result == "created":
            created += 1
        elif result == "updated":
            updated += 1
        else:
            skipped += 1

    return {
        "created": created,
        "updated": updated,
        "skipped": skipped,
        "received": len(items),
    }
