from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.services.collectors.hok import HOKCollector
from app.services.collectors.news import HOKNewsCollector, ValorantNewsCollector
from app.services.collectors.valorant import ValorantCollector
from app.services.ingest import ingest_matches, ingest_news


def _run_one_collector(db: Session, collector: Any) -> dict[str, Any]:
    raw_items = collector.fetch()
    normalized_items = collector.normalize(raw_items)
    ingest_result = ingest_matches(db, collector.game, normalized_items)

    return {
        "game": collector.game,
        "source": collector.source,
        "ingest": ingest_result,
    }


def _run_one_news_collector(db: Session, collector: Any) -> dict[str, Any]:
    raw_items = collector.fetch()
    normalized_items = collector.normalize(raw_items)
    ingest_result = ingest_news(db, collector.game, normalized_items)

    return {
        "game": collector.game,
        "source": collector.source,
        "ingest": ingest_result,
    }


def run_collect_once(db: Session, game: str = "all", include_news: bool = True) -> dict[str, Any]:
    collectors: list[Any] = []
    news_collectors: list[Any] = []

    if game in ("all", "hok"):
        collectors.append(HOKCollector())
        if include_news:
            news_collectors.append(HOKNewsCollector())
    if game in ("all", "valorant"):
        collectors.append(ValorantCollector())
        if include_news:
            news_collectors.append(ValorantNewsCollector())

    results = []
    for collector in collectors:
        results.append(_run_one_collector(db, collector))

    news_results = []
    for collector in news_collectors:
        news_results.append(_run_one_news_collector(db, collector))

    db.commit()
    return {
        "game": game,
        "include_news": include_news,
        "run_at": datetime.utcnow().isoformat(),
        "results": results,
        "news_results": news_results,
    }
