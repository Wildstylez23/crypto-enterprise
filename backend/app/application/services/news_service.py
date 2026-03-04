from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.request import urlopen
from xml.etree import ElementTree

from app.core.config import get_settings


class NewsService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._items: list[dict] = []
        self._last_refresh_at: str | None = None

    async def list_news(self, limit: int = 30) -> dict:
        if not self._items:
            await self.refresh(limit=limit)
        return {
            "items": self._items[: max(1, min(limit, 100))],
            "last_refresh_at": self._last_refresh_at,
            "source": "rss-curated",
        }

    async def refresh(self, limit: int = 30) -> dict:
        items = await asyncio.to_thread(self._fetch_and_parse)
        if not items:
            items = self._fallback_items()

        items.sort(key=lambda row: row["published_at"], reverse=True)
        self._items = items[: max(1, min(limit, 120))]
        self._last_refresh_at = datetime.now(timezone.utc).isoformat()
        return {
            "items": self._items,
            "last_refresh_at": self._last_refresh_at,
            "source": "rss-curated",
        }

    def _fetch_and_parse(self) -> list[dict]:
        rows: list[dict] = []
        seen_links: set[str] = set()

        for feed_url in self.settings.news_rss_urls_list:
            try:
                with urlopen(feed_url, timeout=5) as response:
                    payload = response.read()
                root = ElementTree.fromstring(payload)
                for item in root.findall(".//item")[:25]:
                    title = (item.findtext("title") or "").strip()
                    link = (item.findtext("link") or "").strip()
                    pub_date = (item.findtext("pubDate") or "").strip()
                    source = (item.findtext("source") or feed_url).strip()

                    if not title or not link or link in seen_links:
                        continue
                    seen_links.add(link)

                    published_at = self._parse_date(pub_date)
                    rows.append(
                        {
                            "title": title,
                            "url": link,
                            "source": source,
                            "published_at": published_at,
                        }
                    )
            except Exception:
                continue
        return rows

    def _parse_date(self, value: str) -> str:
        if not value:
            return datetime.now(timezone.utc).isoformat()
        try:
            parsed = parsedate_to_datetime(value)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc).isoformat()
        except Exception:
            return datetime.now(timezone.utc).isoformat()

    def _fallback_items(self) -> list[dict]:
        now = datetime.now(timezone.utc).isoformat()
        return [
            {
                "title": "No RSS items available yet. Check feed connectivity.",
                "url": "https://example.invalid/news/unavailable",
                "source": "system",
                "published_at": now,
            }
        ]
