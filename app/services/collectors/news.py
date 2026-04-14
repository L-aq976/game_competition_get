from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from app.services.collectors.base import BaseCollector, HttpJSONMixin


class BilibiliRecommendNewsCollector(BaseCollector, HttpJSONMixin):
    source = "bilibili_esports"
    gid: int
    game: str
    game_name: str
    keywords: tuple[str, ...]

    def fetch(self) -> list[dict[str, Any]]:
        data = self._get_json("/x/esports/season/recommend", {"gid": self.gid})
        if isinstance(data, dict):
            payload_list = [data]
        elif isinstance(data, list):
            payload_list = [x for x in data if isinstance(x, dict)]
        else:
            return []

        items: list[dict[str, Any]] = []
        for payload in payload_list:
            game_id = self._to_int((payload.get("game") or {}).get("id"), 0)
            if game_id != self.gid:
                continue

            for video in payload.get("videos") or []:
                if isinstance(video, dict):
                    video["_item_type"] = "video"
                    items.append(video)

            for contest in payload.get("contests") or []:
                if isinstance(contest, dict):
                    contest["_item_type"] = "contest"
                    items.append(contest)

        return items

    @staticmethod
    def _strip_html(text: str) -> str:
        return re.sub(r"<[^>]+>", "", text or "")

    def _is_relevant_text(self, text: str) -> bool:
        lower_text = text.lower()
        return any(keyword.lower() in lower_text for keyword in self.keywords)

    def normalize(self, raw_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []

        for item in raw_items:
            item_type = item.get("_item_type")
            if item_type == "video":
                normalized_item = self._normalize_video(item)
            elif item_type == "contest":
                normalized_item = self._normalize_contest(item)
            else:
                normalized_item = None

            if normalized_item:
                normalized.append(normalized_item)

        return normalized

    def _normalize_video(self, item: dict[str, Any]) -> dict[str, Any] | None:
        title = self._strip_html(str(item.get("title") or "")).strip()
        summary = self._strip_html(str(item.get("desc") or "")).strip()
        if not title:
            return None

        relevance_text = f"{title} {summary}"
        if not self._is_relevant_text(relevance_text):
            return None

        aid = self._to_int(item.get("aid"), 0)
        short_link = str(item.get("short_link_v2") or "").strip()
        if short_link:
            url = short_link
        elif aid > 0:
            url = f"https://www.bilibili.com/video/av{aid}"
        else:
            return None

        pub_ts = self._to_int(item.get("pubdate"), 0)
        published_at = (
            datetime.fromtimestamp(pub_ts).isoformat()
            if pub_ts > 0
            else datetime.utcnow().isoformat()
        )
        owner = ((item.get("owner") or {}).get("name") or "").strip()
        source_name = f"bilibili_up:{owner}" if owner else "bilibili_video"

        return {
            "title": title,
            "summary": summary[:240] if summary else None,
            "url": url,
            "source": source_name,
            "published_at": published_at,
        }

    def _normalize_contest(self, item: dict[str, Any]) -> dict[str, Any] | None:
        season = item.get("season") or {}
        home = item.get("home") or {}
        away = item.get("away") or {}
        league = str(season.get("title") or self.game_name).strip()
        stage = str(item.get("game_stage") or "").strip()
        team_a = str(home.get("name") or "TBD").strip()
        team_b = str(away.get("name") or "TBD").strip()
        title = f"{league} {stage}: {team_a} vs {team_b}".strip()

        status_code = self._to_int(item.get("contest_status"), 1)
        status_map = {1: "scheduled", 2: "live", 3: "finished"}
        status = status_map.get(status_code, "scheduled")
        score_a = self._to_int(item.get("home_score"), 0)
        score_b = self._to_int(item.get("away_score"), 0)
        summary = f"状态: {status} | 比分: {score_a}-{score_b}"

        contest_id = self._to_int(item.get("id"), 0)
        season_id = self._to_int(item.get("season_id"), 0)
        playback_url = str(item.get("play_back") or "").strip()
        collection_url = str(item.get("collection_url") or "").strip()

        if playback_url:
            url = playback_url
        elif collection_url:
            url = collection_url
        elif contest_id > 0:
            url = f"https://www.bilibili.com/match/contest/{contest_id}"
        elif season_id > 0:
            url = f"https://www.bilibili.com/match/game?gid={self.gid}&sid={season_id}"
        else:
            return None

        start_ts = self._to_int(item.get("start_time"), 0)
        published_at = (
            datetime.fromtimestamp(start_ts).isoformat()
            if start_ts > 0
            else datetime.utcnow().isoformat()
        )

        return {
            "title": title,
            "summary": summary,
            "url": url,
            "source": "bilibili_esports_schedule",
            "published_at": published_at,
        }


class HOKNewsCollector(BilibiliRecommendNewsCollector):
    game = "hok"
    game_name = "王者荣耀"
    gid = 3
    keywords = ("王者荣耀", "kpl", "honor of kings")


class ValorantNewsCollector(BilibiliRecommendNewsCollector):
    game = "valorant"
    game_name = "无畏契约"
    gid = 48
    keywords = ("无畏契约", "瓦罗兰特", "valorant", "vct")