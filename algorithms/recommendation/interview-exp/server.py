from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from pipeline import recommend_interview_experiences


def _read_positive_int(env_name: str, default_value: int) -> int:
    raw_value = os.getenv(env_name)
    if raw_value is None:
        return default_value
    try:
        parsed = int(raw_value)
    except ValueError:
        return default_value
    return parsed if parsed > 0 else default_value


MAX_TOP_N = _read_positive_int("INTERVIEW_EXP_MAX_TOP_N", 20)
DEFAULT_TOP_N = min(_read_positive_int("INTERVIEW_EXP_TOP_N_DEFAULT", 10), MAX_TOP_N)

app = FastAPI(title="面经推荐引擎", version="1.0.0")


class RecommendRequest(BaseModel):
    user_id: str = Field(min_length=1)
    target_job_title: str = Field(min_length=1)
    target_job_tags: list[str] = Field(default_factory=list)
    weakness_dimensions: list[str] = Field(default_factory=list)
    dimension_gap_scores: dict[str, float] | None = None
    user_skills: list[str] = Field(default_factory=list)
    exclude_exp_ids: list[str] = Field(default_factory=list)
    top_n: int = Field(default=DEFAULT_TOP_N, ge=1, le=MAX_TOP_N)
    include_debug: bool = False


class RecommendationItem(BaseModel):
    exp_id: str
    title: str
    company: str
    job_role: str
    publish_time: str
    score: float
    tags: list[str]
    matched_weakness_dimensions: list[str]
    reason: str
    ai_summary: str
    high_frequency_questions: list[str]
    score_breakdown: dict[str, float] | None = None


class RecommendResponse(BaseModel):
    request_id: str
    generated_at: str
    items: list[RecommendationItem]
    stats: dict[str, int | float]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "module": "interview-exp-recommendation"}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest) -> RecommendResponse:
    try:
        items, stats = recommend_interview_experiences(
            user_id=req.user_id,
            target_job_title=req.target_job_title,
            target_job_tags=req.target_job_tags,
            weakness_dimensions=req.weakness_dimensions,
            dimension_gap_scores=req.dimension_gap_scores,
            user_skills=req.user_skills,
            top_n=req.top_n,
            exclude_exp_ids=req.exclude_exp_ids,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"推荐服务异常: {exc}") from exc

    if not req.include_debug:
        for item in items:
            item.pop("score_breakdown", None)

    return RecommendResponse(
        request_id=str(uuid4()),
        generated_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        items=[RecommendationItem.model_validate(item) for item in items],
        stats=stats,
    )


if __name__ == "__main__":
    host = os.getenv("INTERVIEW_EXP_HOST", "0.0.0.0")
    port = _read_positive_int("INTERVIEW_EXP_PORT", 5001)
    uvicorn.run(app, host=host, port=port)
