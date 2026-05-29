"""Track-record endpoint: how past recommendations actually turned out."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from ..analysis.pipeline import AnalysisPipeline
from ..deps import get_pipeline
from ..store.tracker import compute_track_record, refresh_outcomes

router = APIRouter(tags=["track-record"])


@router.get("/track-record")
async def track_record(
    refresh: bool = True,
    pipeline: AnalysisPipeline = Depends(get_pipeline),
) -> dict[str, Any]:
    if refresh:
        # Re-check settled markets before computing metrics.
        await refresh_outcomes(pipeline.store, pipeline.client)
    return compute_track_record(pipeline.store)
