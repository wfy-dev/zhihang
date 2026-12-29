from __future__ import annotations

import re
import json
import os
from datetime import datetime, timezone
from typing import Any

from mock_data import get_mock_interview_experiences

ABILITY_DIMENSIONS = {
    "professional_skill",
    "project_experience",
    "communication",
    "learning_ability",
    "pressure_resistance",
    "career_fit",
}


def _coerce_experience_item(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    exp_id = str(raw.get("exp_id", "")).strip()
    if not exp_id:
        return None
    tags = raw.get("tags", [])
    covered_dimensions = raw.get("covered_dimensions", [])
    high_frequency_questions = raw.get("high_frequency_questions", [])
    return {
        "exp_id": exp_id,
        "title": str(raw.get("title", "")),
        "company": str(raw.get("company", "")),
        "job_role": str(raw.get("job_role", "")),
        "publish_time": str(raw.get("publish_time", "")),
        "tags": list(tags) if isinstance(tags, list) else [],
        "covered_dimensions": list(covered_dimensions) if isinstance(covered_dimensions, list) else [],
        "like_count": int(raw.get("like_count", 0) or 0),
        "collect_count": int(raw.get("collect_count", 0) or 0),
        "ai_summary": str(raw.get("ai_summary", "暂无摘要")),
        "high_frequency_questions": list(high_frequency_questions) if isinstance(high_frequency_questions, list) else [],
    }


def _load_experiences_from_file(path: str) -> list[dict[str, Any]] | None:
    if not path.strip():
        return None
    if not os.path.exists(path):
        return None

    with open(path, "r", encoding="utf-8") as file:
        payload = json.load(file)

    if isinstance(payload, dict):
        if isinstance(payload.get("experiences"), list):
            raw_items = payload["experiences"]
        elif isinstance(payload.get("items"), list):
            raw_items = payload["items"]
        else:
            raw_items = []
    elif isinstance(payload, list):
        raw_items = payload
    else:
        raw_items = []

    normalized = [_coerce_experience_item(item) for item in raw_items]
    return [item for item in normalized if item is not None]


def _extract_tokens(text: str) -> set[str]:
    if not text:
        return set()
    return set(re.findall(r"[a-zA-Z0-9\u4e00-\u9fff]+", text.lower()))


def _normalize_keywords(values: list[str] | None) -> set[str]:
    if not values:
        return set()
    keywords = set()
    for value in values:
        keywords |= _extract_tokens(value)
    return keywords


def _parse_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return datetime.now(timezone.utc)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def _compute_role_score(target_job_title: str, target_job_tags: list[str], exp: dict[str, Any]) -> float:
    target_tokens = _extract_tokens(target_job_title) | _normalize_keywords(target_job_tags)
    if not target_tokens:
        return 0.0

    exp_text = " ".join(
        [
            str(exp.get("title", "")),
            str(exp.get("job_role", "")),
            " ".join(exp.get("tags", [])),
        ]
    )
    exp_tokens = _extract_tokens(exp_text)
    overlap = len(target_tokens & exp_tokens) / max(len(target_tokens), 1)

    exact_bonus = 0.0
    target_text = target_job_title.strip().lower()
    if target_text and target_text in exp_text.lower():
        exact_bonus = 0.35

    return round(min(1.0, overlap + exact_bonus), 4)


def _build_dimension_weights(
    weakness_dimensions: list[str],
    dimension_gap_scores: dict[str, float] | None,
) -> dict[str, float]:
    weights: dict[str, float] = {}
    if dimension_gap_scores:
        for dimension, gap_score in dimension_gap_scores.items():
            if dimension in ABILITY_DIMENSIONS and gap_score > 0:
                weights[dimension] = float(gap_score)

    for dimension in weakness_dimensions:
        if dimension in ABILITY_DIMENSIONS:
            weights.setdefault(dimension, 1.0)

    if not weights:
        return {}

    total = sum(weights.values())
    return {dimension: value / total for dimension, value in weights.items()}


def _compute_weakness_score(exp: dict[str, Any], dimension_weights: dict[str, float]) -> tuple[float, list[str]]:
    if not dimension_weights:
        return 0.0, []

    covered_dimensions = [dimension for dimension in exp.get("covered_dimensions", []) if dimension in ABILITY_DIMENSIONS]
    matched_dimensions = [dimension for dimension in covered_dimensions if dimension in dimension_weights]
    if not matched_dimensions:
        return 0.0, []

    score = sum(dimension_weights[dimension] for dimension in matched_dimensions)
    return round(min(1.0, score), 4), matched_dimensions


def _compute_skill_score(user_skills: list[str], exp: dict[str, Any]) -> tuple[float, list[str]]:
    user_skill_tokens = _normalize_keywords(user_skills)
    if not user_skill_tokens:
        return 0.0, []

    exp_skill_tokens = _normalize_keywords(exp.get("tags", []))
    matched = sorted(user_skill_tokens & exp_skill_tokens)
    if not matched:
        return 0.0, []

    return round(len(matched) / max(len(user_skill_tokens), 1), 4), matched


def _compute_quality_score(exp: dict[str, Any]) -> float:
    like_count = max(int(exp.get("like_count", 0) or 0), 0)
    collect_count = max(int(exp.get("collect_count", 0) or 0), 0)
    score = (like_count + collect_count * 1.5) / 320
    return round(min(1.0, score), 4)


def _compute_recency_score(exp: dict[str, Any]) -> float:
    publish_time = _parse_datetime(exp.get("publish_time"))
    days = max((datetime.now(timezone.utc) - publish_time).days, 0)
    if days <= 7:
        return 1.0
    if days <= 30:
        return 0.85
    if days <= 90:
        return 0.65
    if days <= 180:
        return 0.45
    return 0.25


def _build_reason(
    role_score: float,
    matched_dimensions: list[str],
    matched_skills: list[str],
    quality_score: float,
    recency_score: float,
) -> str:
    reasons: list[str] = []
    if role_score >= 0.5:
        reasons.append("目标岗位标签匹配度高")
    if matched_dimensions:
        reasons.append(f"覆盖短板维度：{', '.join(matched_dimensions)}")
    if matched_skills:
        reasons.append(f"命中技能标签：{', '.join(matched_skills[:4])}")
    if quality_score >= 0.6:
        reasons.append("社区反馈质量较高")
    if recency_score >= 0.85:
        reasons.append("发布时间较新")
    if not reasons:
        reasons.append("综合相关度较高")
    return "；".join(reasons)


def recommend_interview_experiences(
    user_id: str,
    target_job_title: str,
    target_job_tags: list[str] | None = None,
    weakness_dimensions: list[str] | None = None,
    dimension_gap_scores: dict[str, float] | None = None,
    user_skills: list[str] | None = None,
    top_n: int = 10,
    exclude_exp_ids: list[str] | None = None,
    experiences: list[dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, int | float]]:
    if not user_id.strip():
        raise ValueError("user_id 不能为空")
    if not target_job_title.strip():
        raise ValueError("target_job_title 不能为空")
    if top_n < 1:
        raise ValueError("top_n 必须大于等于 1")

    target_job_tags = target_job_tags or []
    weakness_dimensions = weakness_dimensions or []
    user_skills = user_skills or []
    exclude_set = set(exclude_exp_ids or [])

    if experiences is not None:
        candidates_source = experiences
    else:
        external_data_path = os.getenv("INTERVIEW_EXP_DATA_PATH", "").strip()
        external_items = None
        if external_data_path:
            try:
                external_items = _load_experiences_from_file(external_data_path)
            except (OSError, ValueError, json.JSONDecodeError):
                external_items = None
        candidates_source = external_items if external_items else get_mock_interview_experiences()
    dimension_weights = _build_dimension_weights(weakness_dimensions, dimension_gap_scores)

    score_weights = {
        "role": 0.35,
        "weakness": 0.30,
        "skill": 0.15,
        "quality": 0.10,
        "recency": 0.10,
    }

    ranked_items: list[dict[str, Any]] = []
    for exp in candidates_source:
        exp_id = str(exp.get("exp_id", "")).strip()
        if not exp_id or exp_id in exclude_set:
            continue

        role_score = _compute_role_score(target_job_title, target_job_tags, exp)
        weakness_score, matched_dimensions = _compute_weakness_score(exp, dimension_weights)
        skill_score, matched_skills = _compute_skill_score(user_skills, exp)
        quality_score = _compute_quality_score(exp)
        recency_score = _compute_recency_score(exp)

        total_score = (
            role_score * score_weights["role"]
            + weakness_score * score_weights["weakness"]
            + skill_score * score_weights["skill"]
            + quality_score * score_weights["quality"]
            + recency_score * score_weights["recency"]
        )

        item = {
            "exp_id": exp_id,
            "title": str(exp.get("title", "")),
            "company": str(exp.get("company", "")),
            "job_role": str(exp.get("job_role", "")),
            "publish_time": str(exp.get("publish_time", "")),
            "score": round(total_score, 4),
            "tags": list(exp.get("tags", [])),
            "matched_weakness_dimensions": matched_dimensions,
            "reason": _build_reason(role_score, matched_dimensions, matched_skills, quality_score, recency_score),
            "ai_summary": str(exp.get("ai_summary", "暂无摘要")),
            "high_frequency_questions": list(exp.get("high_frequency_questions", [])),
            "score_breakdown": {
                "role": round(role_score, 4),
                "weakness": round(weakness_score, 4),
                "skill": round(skill_score, 4),
                "quality": round(quality_score, 4),
                "recency": round(recency_score, 4),
            },
        }
        ranked_items.append(item)

    ranked_items.sort(
        key=lambda item: (item["score"], _parse_datetime(item["publish_time"])),
        reverse=True,
    )

    used_fallback = 0
    if not ranked_items:
        fallback_pool = [
            exp for exp in candidates_source if str(exp.get("exp_id", "")).strip() and str(exp.get("exp_id", "")).strip() not in exclude_set
        ]
        fallback_items: list[dict[str, Any]] = []
        for exp in fallback_pool:
            exp_id = str(exp.get("exp_id"))
            quality_score = _compute_quality_score(exp)
            recency_score = _compute_recency_score(exp)
            total_score = round(quality_score * 0.6 + recency_score * 0.4, 4)
            fallback_items.append(
                {
                    "exp_id": exp_id,
                    "title": str(exp.get("title", "")),
                    "company": str(exp.get("company", "")),
                    "job_role": str(exp.get("job_role", "")),
                    "publish_time": str(exp.get("publish_time", "")),
                    "score": total_score,
                    "tags": list(exp.get("tags", [])),
                    "matched_weakness_dimensions": [],
                    "reason": "冷启动兜底：暂未命中强相关标签，按热度与时效推荐。",
                    "ai_summary": str(exp.get("ai_summary", "暂无摘要")),
                    "high_frequency_questions": list(exp.get("high_frequency_questions", [])),
                    "score_breakdown": {
                        "role": 0.0,
                        "weakness": 0.0,
                        "skill": 0.0,
                        "quality": round(quality_score, 4),
                        "recency": round(recency_score, 4),
                    },
                }
            )

        fallback_items.sort(
            key=lambda item: (item["score"], _parse_datetime(item["publish_time"])),
            reverse=True,
        )
        ranked_items = fallback_items
        used_fallback = 1 if ranked_items else 0

    items = ranked_items[:top_n]
    average_score = round(sum(item["score"] for item in items) / len(items), 4) if items else 0.0

    stats: dict[str, int | float] = {
        "candidate_count": len(ranked_items),
        "returned_count": len(items),
        "requested_top_n": top_n,
        "used_fallback": used_fallback,
        "exclude_count": len(exclude_set),
        "average_score": average_score,
    }
    return items, stats
