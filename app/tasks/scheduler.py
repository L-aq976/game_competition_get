from datetime import datetime, timedelta
from threading import Lock

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import func, select

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.match import Match
from app.services.collect_runner import run_collect_once


scheduler = BackgroundScheduler()
_collect_lock = Lock()


def _collect_with_lock(game: str = "all") -> None:
    if not _collect_lock.acquire(blocking=False):
        print("collect job skipped: previous run still in progress")
        return

    db = SessionLocal()
    try:
        result = run_collect_once(db, game=game)
        print(f"collect job completed: {result}")
    except Exception as exc:
        db.rollback()
        print(f"collect job failed: {exc}")
    finally:
        db.close()
        _collect_lock.release()


def sample_collect_job() -> None:
    _collect_with_lock(game="all")


def _has_active_matches_window() -> bool:
    db = SessionLocal()
    now = datetime.utcnow()
    window_end = now + timedelta(minutes=settings.collect_active_window_minutes)
    window_start = now - timedelta(minutes=15)

    try:
        live_count = db.scalar(
            select(func.count(Match.id)).where(Match.status == "live")
        )
        if (live_count or 0) > 0:
            return True

        upcoming_count = db.scalar(
            select(func.count(Match.id)).where(
                Match.status == "scheduled",
                Match.start_time >= window_start,
                Match.start_time <= window_end,
            )
        )
        return (upcoming_count or 0) > 0
    finally:
        db.close()


def active_window_collect_job() -> None:
    if not _has_active_matches_window():
        return
    _collect_with_lock(game="all")


def start_scheduler() -> None:
    if scheduler.running:
        return
    scheduler.add_job(
        sample_collect_job,
        "interval",
        seconds=settings.collect_interval_seconds,
        id="sample_collect_job",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.add_job(
        active_window_collect_job,
        "interval",
        seconds=settings.collect_live_interval_seconds,
        id="active_window_collect_job",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )

    if settings.collect_run_on_startup:
        scheduler.add_job(
            sample_collect_job,
            "date",
            run_date=datetime.utcnow(),
            id="startup_collect_job",
            replace_existing=True,
        )

    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
