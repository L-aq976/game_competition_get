from datetime import datetime
from typing import Any

from app.services.collectors.base import BaseCollector, HttpJSONMixin


class ValorantCollector(BaseCollector, HttpJSONMixin):
    game = "valorant"
    source = "bilibili_esports"
    gid = 48

    def _season_map(self) -> dict[int, str]:
        data = self._get_json("/x/esports/game/list")
        season_map: dict[int, str] = {}
        if not isinstance(data, list):
            return season_map

        for game_item in data:
            if not isinstance(game_item, dict) or game_item.get("id") != self.gid:
                continue
            for season in game_item.get("seasons") or []:
                sid = self._to_int((season or {}).get("id"), 0)
                title = (season or {}).get("title")
                if sid > 0 and title:
                    season_map[sid] = title
            break
        return season_map

    def fetch(self) -> list[dict[str, Any]]:
        season_map = self._season_map()
        if not season_map:
            return []

        seen_ids: set[int] = set()
        items: list[dict[str, Any]] = []
        for sid, season_title in season_map.items():
            data = self._get_json("/x/esports/component/contests/link", {"sid": sid})
            if not isinstance(data, dict):
                continue

            for key in ("future", "history"):
                for contest in data.get(key) or []:
                    if not isinstance(contest, dict):
                        continue
                    contest_id = self._to_int(contest.get("id"), 0)
                    if contest_id > 0 and contest_id in seen_ids:
                        continue
                    if contest_id > 0:
                        seen_ids.add(contest_id)

                    contest["_season_title"] = season_title
                    items.append(contest)
        return items

    def normalize(self, raw_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        for item in raw_items:
            home = item.get("home") or {}
            away = item.get("away") or {}
            contest_status = self._to_int(item.get("contest_status"), 1)

            if contest_status == 3:
                status = "finished"
            elif contest_status == 2:
                status = "live"
            else:
                status = "scheduled"

            start_ts = self._to_int(item.get("start_time"), 0)
            start_time = (
                datetime.fromtimestamp(start_ts).isoformat()
                if start_ts > 0
                else datetime.utcnow().isoformat()
            )

            league = item.get("_season_title") or "无畏契约"
            stage = (item.get("game_stage") or "").strip()
            event_name = f"{league} {stage}".strip()
            season_id = self._to_int(item.get("season_id"), 0)
            fallback_url = (
                f"https://www.bilibili.com/match/game?gid={self.gid}&sid={season_id}"
                if season_id > 0
                else f"https://www.bilibili.com/match/game?gid={self.gid}"
            )

            normalized.append(
                {
                    "event_name": event_name,
                    "league": league,
                    "status": status,
                    "start_time": start_time,
                    "team_a": home.get("name"),
                    "team_b": away.get("name"),
                    "score_a": self._to_int(item.get("home_score"), 0),
                    "score_b": self._to_int(item.get("away_score"), 0),
                    "source_url": item.get("play_back")
                    or item.get("collection_url")
                    or fallback_url,
                }
            )

        return normalized
