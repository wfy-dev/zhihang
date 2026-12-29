from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from algorithms.agents.common.ability_dimensions import AbilityDimensionError, canonicalize_dimension

from .resource_library import search_resources

_RESOURCE_TYPE_MAP = {
    "course": "course",
    "project": "project",
    "exercise": "practice",
    "interview_prep": "interview_exp",
}


def build_learning_path(
    *,
    diagnosis_report: dict[str, Any],
    user_id: str,
    target_job_title: str,
    request_id: str,
) -> dict[str, Any]:
    if not isinstance(diagnosis_report, dict) or not diagnosis_report:
        raise ValueError("diagnosis_report 必须是非空字典")
    if not user_id or not isinstance(user_id, str):
        raise ValueError("user_id 必须是非空字符串")
    if not target_job_title or not isinstance(target_job_title, str):
        raise ValueError("target_job_title 必须是非空字符串")
    if not request_id or not isinstance(request_id, str):
        raise ValueError("request_id 必须是非空字符串")

    top_gaps = _normalize_top_gaps(diagnosis_report.get("top_gap_dimensions"))
    gap_score_map = _extract_gap_score_map(diagnosis_report.get("gap_details"))

    weeks: list[dict[str, Any]] = []
    total_hours = 0.0
    week_index = 1
    for gap_dim in top_gaps[:4]:
        resources = search_resources(str(gap_dim), gap_score=gap_score_map.get(gap_dim, 18.0))
        tasks = _build_tasks(resources, gap_dim, week_index)
        week_hours = sum(float(task["estimated_hours"]) for task in tasks)
        total_hours += week_hours
        weeks.append(
            {
                "week": week_index,
                "theme": _week_theme(gap_dim),
                "milestone": _week_milestone(gap_dim),
                "tasks": tasks,
            }
        )
        week_index += 1

    if not weeks:
        weeks = [_fallback_week()]
        total_hours = float(weeks[0]["tasks"][0]["estimated_hours"])

    return {
        "plan_id": f"plan_{uuid4().hex[:12]}",
        "user_id": user_id,
        "target_job_title": target_job_title,
        "generated_at": _iso_now(),
        "total_weeks": len(weeks),
        "estimated_total_hours": round(total_hours, 1),
        "expected_match_improvement": "预计 4 周内岗位匹配度提升 8%-15%",
        "weeks": weeks,
    }


def _build_tasks(resources: list[dict[str, Any]], gap_dim: str, week_index: int) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    for index, resource in enumerate(resources[:2], start=1):
        raw_type = str(resource.get("type") or "exercise")
        mapped_type = _RESOURCE_TYPE_MAP.get(raw_type, "practice")
        estimated_hours = _safe_hours(resource.get("estimated_hours"), fallback=2.0)
        tasks.append(
            {
                "task_id": f"task_{week_index}_{index}_{uuid4().hex[:6]}",
                "title": str(resource.get("title") or f"{gap_dim} 训练任务"),
                "resource_type": mapped_type,
                "resource_id": str(resource.get("id") or ""),
                "estimated_hours": estimated_hours,
                "notes": str(resource.get("description") or ""),
            }
        )
    return tasks or [
        {
            "task_id": f"task_{week_index}_fallback_{uuid4().hex[:6]}",
            "title": f"{gap_dim} 定向练习",
            "resource_type": "practice",
            "estimated_hours": 2.0,
            "notes": "完成 1 次模拟问答与复盘。",
        }
    ]


def _week_theme(gap_dim: str) -> str:
    labels = {
        "professional_skill": "专业技能补强",
        "project_experience": "项目表达深化",
        "communication": "结构化沟通训练",
        "learning_ability": "学习效率提升",
        "pressure_resistance": "高压场景稳定性训练",
        "career_fit": "岗位匹配与职业规划",
    }
    return labels.get(gap_dim, "能力补强")


def _week_milestone(gap_dim: str) -> str:
    labels = {
        "professional_skill": "输出 1 份核心技术知识复盘。",
        "project_experience": "完成 1 套 STAR 项目讲述模板。",
        "communication": "完成 2 次结构化表达模拟。",
        "learning_ability": "沉淀 1 份可复用学习模板。",
        "pressure_resistance": "完成 2 次限时问答训练。",
        "career_fit": "形成目标岗位能力差距对齐计划。",
    }
    return labels.get(gap_dim, "完成本周学习任务并复盘。")


def _fallback_week() -> dict[str, Any]:
    return {
        "week": 1,
        "theme": "综合能力补强",
        "milestone": "完成 1 次模拟面试与复盘。",
        "tasks": [
            {
                "task_id": f"task_fallback_{uuid4().hex[:8]}",
                "title": "完成一次岗位模拟问答训练",
                "resource_type": "practice",
                "estimated_hours": 2.0,
                "notes": "聚焦回答结构、证据与结果表达。",
            }
        ],
    }


def _normalize_top_gaps(raw_top_gaps: Any) -> list[str]:
    if not isinstance(raw_top_gaps, list):
        return ["professional_skill"]
    normalized: list[str] = []
    for value in raw_top_gaps:
        try:
            dimension = canonicalize_dimension(str(value))
        except (AbilityDimensionError, AttributeError):
            continue
        if dimension in normalized:
            continue
        normalized.append(dimension)
    return normalized or ["professional_skill"]


def _extract_gap_score_map(raw_gap_details: Any) -> dict[str, float]:
    if not isinstance(raw_gap_details, list):
        return {}
    score_map: dict[str, float] = {}
    for item in raw_gap_details:
        if not isinstance(item, dict):
            continue
        try:
            dimension = canonicalize_dimension(str(item.get("dimension")))
        except (AbilityDimensionError, AttributeError):
            continue
        score_map[dimension] = _safe_gap_score(item.get("gap_score"))
    return score_map


def _safe_hours(value: Any, fallback: float) -> float:
    try:
        hours = float(value)
    except (TypeError, ValueError):
        return fallback
    return round(max(hours, 0.5), 1)


def _safe_gap_score(value: Any, fallback: float = 18.0) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return fallback
    return round(max(score, 0.0), 1)


def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
