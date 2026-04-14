from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Game Competition Hub"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    debug: bool = True

    database_url: str = (
        "mysql+pymysql://root:password@127.0.0.1:3306/game_competition"
        "?charset=utf8mb4"
    )
    init_db_on_start: bool = True

    collect_interval_seconds: int = 300
    collect_live_interval_seconds: int = 60
    collect_active_window_minutes: int = 180
    collect_run_on_startup: bool = True
    web_auto_refresh_seconds: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
