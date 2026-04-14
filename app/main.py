from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.db.base import Base
from app.db.schema_fix import ensure_team_unique_index
from app.db.session import engine
from app.models import match, match_game, news, team  # noqa: F401
from app.routers.api import router as api_router
from app.routers.web import router as web_router
from app.tasks.scheduler import start_scheduler, stop_scheduler


app = FastAPI(title=settings.app_name, debug=settings.debug)
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(web_router)
app.include_router(api_router)


@app.on_event("startup")
def on_startup() -> None:
    if settings.init_db_on_start:
        Base.metadata.create_all(bind=engine)
        ensure_team_unique_index(engine)
    start_scheduler()


@app.on_event("shutdown")
def on_shutdown() -> None:
    stop_scheduler()


@app.get("/ping")
def ping() -> dict[str, str]:
    return {"message": "pong"}
