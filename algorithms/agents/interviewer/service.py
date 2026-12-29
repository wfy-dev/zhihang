from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4
from algorithms.agents.planner.job_profiles import get_job_requirements


_DIMENSION_KEYS = (
    "professional_skill",
    "project_experience",
    "communication",
    "learning_ability",
    "pressure_resistance",
)


def build_interview_session(
    *,
    user_id: str,
    target_job_title: str,
    request_id: str,
) -> dict[str, Any]:
    if not user_id or not isinstance(user_id, str):
        raise ValueError("user_id 必须是非空字符串")
    if not target_job_title or not isinstance(target_job_title, str):
        raise ValueError("target_job_title 必须是非空字符串")
    if not request_id or not isinstance(request_id, str):
        raise ValueError("request_id 必须是非空字符串")

    now = _iso_now()
    profile = _resolve_job_profile(target_job_title)
    difficulty = _resolve_difficulty(target_job_title, profile)
    question_records = _build_question_records(target_job_title, difficulty, profile, now)
    dimension_scores = _build_dimension_scores(target_job_title, difficulty, profile)
    overall_score = round(
        (
            dimension_scores["professional_skill"]
            + dimension_scores["project_experience"]
            + dimension_scores["communication"]
            + dimension_scores["learning_ability"]
            + dimension_scores["pressure_resistance"]
        )
        / 5,
        1,
    )

    return {
        "session_id": f"sess_{uuid4().hex[:12]}",
        "user_id": user_id,
        "target_job_title": target_job_title,
        "interview_mode": "text",
        "difficulty": difficulty,
        "started_at": now,
        "ended_at": now,
        "question_records": question_records,
        "overall_score": overall_score,
        "dimension_scores": dimension_scores,
    }

def _resolve_job_profile(target_job_title: str) -> dict[str, Any]:
    profile = get_job_requirements(target_job_title)
    if not isinstance(profile, dict):
        return {}
    return profile


def _resolve_difficulty(target_job_title: str, profile: dict[str, Any]) -> str:
    difficulty = str(profile.get("difficulty_level") or "").strip().lower()
    if difficulty in ("easy", "medium", "hard"):
        return difficulty

    title = target_job_title.lower()
    if any(keyword in title for keyword in ("算法", "ai", "ml", "data")):
        return "hard"
    if any(keyword in title for keyword in ("测试", "test", "qa")):
        return "easy"
    return "medium"


def _build_question_records(
    target_job_title: str,
    difficulty: str,
    profile: dict[str, Any],
    now: str,
) -> list[dict[str, Any]]:
    key_skills = _normalize_string_list(profile.get("key_skills"))
    typical_projects = _normalize_string_list(profile.get("typical_projects"))
    primary_skill = key_skills[0] if key_skills else "岗位核心技能"
    project_topic = typical_projects[0] if typical_projects else "代表性项目"

    base_records: list[dict[str, Any]] = [
        _build_question_record(
            phase="self_intro",
            question=(
                f"请做一个简短自我介绍，并重点说明你在“{target_job_title}”方向最有代表性的项目经历。"
            ),
            answer=(
                "我最近的工作重心是围绕岗位目标做实战交付，能够从需求拆解到上线复盘完整闭环。"
            ),
            score=79.0,
            feedback="表达结构清晰，建议补充可量化结果与技术取舍依据。",
            asked_at=now,
            answered_at=now,
        ),
        _build_question_record(
            phase="skill_probe",
            question=f"围绕 {primary_skill}，请说明你如何在真实业务中落地并衡量效果。",
            answer=(
                f"我会先建立 {primary_skill} 的目标指标，再通过分阶段实验和监控数据验证优化效果。"
            ),
            score=78.0,
            feedback="方案思路完整，建议补充失败尝试与最终决策依据。",
            asked_at=now,
            answered_at=now,
        ),
        _build_question_record(
            phase="project_deep_dive",
            question=f"请选择一个“{project_topic}”相关项目，展开说明问题定位、方案权衡与结果复盘。",
            answer="我通常先明确问题边界，再对候选方案做成本收益评估，最后用结果指标和复盘结论闭环。",
            score=80.0,
            feedback="问题拆解较好，可继续强化风险预案和协作沟通细节。",
            asked_at=now,
            answered_at=now,
        ),
    ]

    if difficulty == "hard":
        base_records.append(
            _build_question_record(
                phase="pressure_simulation",
                question="若线上核心指标连续波动，你如何在高压场景下稳定推进排障与协同？",
                answer="我会先止血再定位，通过分层排查与同步机制保证关键路径稳定，同时给出阶段性回报。",
                score=76.0,
                feedback="抗压思路较完整，建议补充跨团队升级路径与时间管理策略。",
                asked_at=now,
                answered_at=now,
            )
        )
    return base_records


def _build_question_record(
    *,
    phase: str,
    question: str,
    answer: str,
    score: float,
    feedback: str,
    asked_at: str,
    answered_at: str,
) -> dict[str, Any]:
    return {
        "question_id": f"q_{uuid4().hex[:8]}",
        "phase": phase,
        "question": question,
        "answer": answer,
        "score": _clamp_score(score),
        "feedback": feedback,
        "asked_at": asked_at,
        "answered_at": answered_at,
    }


def _build_dimension_scores(
    target_job_title: str,
    difficulty: str,
    profile: dict[str, Any],
) -> dict[str, float]:
    required_scores = profile.get("required_abilities") if isinstance(profile, dict) else None
    if not isinstance(required_scores, dict):
        required_scores = {}

    base_scores = _dimension_scores_by_job(target_job_title)
    penalty_by_difficulty = {"easy": 4.0, "medium": 6.0, "hard": 9.0}
    penalty = penalty_by_difficulty.get(difficulty, 6.0)

    scores: dict[str, float] = {}
    for dimension in _DIMENSION_KEYS:
        target_score = _clamp_score(required_scores.get(dimension, base_scores.get(dimension, 75.0)))
        scores[dimension] = _clamp_score(target_score - penalty)

    if difficulty == "hard":
        scores["pressure_resistance"] = _clamp_score(scores["pressure_resistance"] - 2.0)
    return scores


def _dimension_scores_by_job(target_job_title: str) -> dict[str, float]:
    title = target_job_title.lower()
    base = {
        "professional_skill": 78.0,
        "project_experience": 75.0,
        "communication": 76.0,
        "learning_ability": 80.0,
        "pressure_resistance": 74.0,
    }
    if any(keyword in title for keyword in ("后端", "backend", "python", "java")):
        base["professional_skill"] = 82.0
        base["project_experience"] = 77.0
    elif any(keyword in title for keyword in ("前端", "frontend", "react", "vue")):
        base["communication"] = 79.0
        base["learning_ability"] = 82.0
    elif any(keyword in title for keyword in ("算法", "ai", "ml", "data")):
        base["professional_skill"] = 84.0
        base["learning_ability"] = 85.0
        base["pressure_resistance"] = 72.0
    return base

def _normalize_string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    normalized: list[str] = []
    for item in value:
        text = str(item).strip()
        if not text:
            continue
        normalized.append(text)
    return normalized


def _clamp_score(value: Any) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0
    return round(max(min(score, 100.0), 0.0), 1)


def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
