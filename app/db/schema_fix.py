from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def ensure_team_unique_index(engine: Engine) -> None:
    """Ensure team uniqueness is scoped by game + name for existing databases."""
    with engine.begin() as conn:
        inspector = inspect(conn)
        if not inspector.has_table("team"):
            return

        indexes = inspector.get_indexes("team")
        unique_constraints = inspector.get_unique_constraints("team")

        has_legacy_unique = any(
            idx.get("name") == "ix_team_name" and idx.get("unique")
            for idx in indexes
        ) or any(uc.get("name") == "ix_team_name" for uc in unique_constraints)

        has_game_name_unique = any(
            idx.get("unique") and idx.get("column_names") == ["game", "name"]
            for idx in indexes
        ) or any(
            uc.get("name") == "uq_team_game_name"
            or uc.get("column_names") == ["game", "name"]
            for uc in unique_constraints
        )

        if has_legacy_unique:
            conn.execute(text("ALTER TABLE team DROP INDEX ix_team_name"))

        if not has_game_name_unique:
            conn.execute(
                text("ALTER TABLE team ADD UNIQUE INDEX uq_team_game_name (game, name)")
            )
