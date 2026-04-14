from abc import ABC, abstractmethod
from typing import Any

import httpx


class BaseCollector(ABC):
    game: str
    source: str

    @abstractmethod
    def fetch(self) -> list[dict[str, Any]]:
        """Fetch raw data from source."""

    @abstractmethod
    def normalize(self, raw_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Normalize to internal schema."""


class HttpJSONMixin:
    api_base = "https://api.bilibili.com"
    timeout = 20.0
    user_agent = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )

    def _get_json(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.api_base}{path}"
        headers = {"User-Agent": self.user_agent}
        try:
            with httpx.Client(timeout=self.timeout, headers=headers) as client:
                resp = client.get(url, params=params)
                resp.raise_for_status()
                payload = resp.json()
                if isinstance(payload, dict) and payload.get("code") == 0:
                    return payload.get("data")
        except Exception:
            return None
        return None

    @staticmethod
    def _to_int(value: Any, default: int = 0) -> int:
        try:
            return int(value)
        except Exception:
            return default
