"""Shared application dependencies (singletons)."""
from __future__ import annotations

from functools import lru_cache

from .analysis.pipeline import AnalysisPipeline
from .config import get_settings


@lru_cache
def get_pipeline() -> AnalysisPipeline:
    return AnalysisPipeline(settings=get_settings())
