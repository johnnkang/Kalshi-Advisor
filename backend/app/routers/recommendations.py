"""Global best-picks endpoint."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query

from ..analysis.pipeline import AnalysisPipeline
from ..deps import get_pipeline

router = APIRouter(tags=["recommendations"])


@router.get("/recommendations")
async def get_recommendations(
    refresh: bool = Query(False, description="Force a fresh pipeline run"),
    limit: int = Query(25, ge=1, le=100),
    actionable_only: bool = Query(True, description="Exclude PASS picks"),
    pipeline: AnalysisPipeline = Depends(get_pipeline),
) -> dict[str, Any]:
    result = pipeline.last_result
    if result is None or refresh:
        result = await pipeline.run()

    recs = result.recommendations
    if actionable_only:
        recs = [r for r in recs if r.side in ("YES", "NO")]
    recs = recs[:limit]

    return {
        "run_id": result.run_id,
        "created_at": result.created_at,
        "ai_enabled": result.ai_enabled,
        "market_count": result.market_count,
        "analyzed_count": result.analyzed_count,
        "recommendations": [r.to_dict() for r in recs],
        "disclaimer": "Informational only — not financial advice. Prediction markets carry risk of total loss.",
    }


@router.post("/refresh")
async def refresh(pipeline: AnalysisPipeline = Depends(get_pipeline)) -> dict[str, Any]:
    result = await pipeline.run()
    return {
        "run_id": result.run_id,
        "market_count": result.market_count,
        "analyzed_count": result.analyzed_count,
        "actionable": sum(1 for r in result.recommendations if r.side in ("YES", "NO")),
    }
