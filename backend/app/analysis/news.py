"""Pluggable news/current-events provider interface.

The default analysis path uses Claude's server-side `web_search` tool (see claude.py), so
no separate news API key is required. This interface exists so a dedicated keyed provider
(NewsAPI, GNews, etc.) can be dropped in later without touching the pipeline.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class NewsItem:
    title: str
    url: str
    snippet: str = ""
    source: str = ""
    published: str = ""


class NewsProvider(Protocol):
    async def search(self, query: str, *, limit: int = 5) -> list[NewsItem]:
        ...


class NullNewsProvider:
    """No-op provider. Current events are handled by Claude's web_search tool instead."""

    async def search(self, query: str, *, limit: int = 5) -> list[NewsItem]:
        return []
