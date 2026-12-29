from __future__ import annotations

from dataclasses import dataclass
from typing import Any


ABILITY_LABELS = {
    "professional_skill": "专业技能",
    "project_experience": "项目经验",
    "communication": "沟通表达",
    "learning_ability": "学习能力",
    "pressure_resistance": "抗压能力",
}

ABILITY_RESOURCE_TYPE_WEIGHTS = {
    "professional_skill": {"course": 1.0, "exercise": 0.95, "project": 0.75, "article": 0.6, "video": 0.8},
    "project_experience": {"project": 1.0, "exercise": 0.7, "course": 0.65, "video": 0.7, "interview": 0.6},
    "communication": {"interview": 1.0, "article": 0.75, "video": 0.75, "course": 0.6},
    "learning_ability": {"course": 0.9, "exercise": 0.8, "article": 0.7, "project": 0.7},
    "pressure_resistance": {"project": 0.85, "exercise": 0.8, "interview": 0.75, "course": 0.6, "video": 0.6},
}

DIFFICULTY_LEVELS = {"basic": 1, "intermediate": 2, "advanced": 3}
SCORE_WEIGHTS = {
    "skill_coverage": 0.42,
    "ability_gap": 0.24,
    "resource_type": 0.14,
    "time_efficiency": 0.12,
    "difficulty_fit": 0.08,
}


@dataclass(frozen=True)
class ResourceScore:
    resource: dict[str, Any]
    priority_score: float
    reason: str
    score_detail: dict[str, float]


def build_learning_recommendation(
    user_profile: dict[str, Any],
    job_requirement: dict[str, Any],
    learning_resources: list[dict[str, Any]],
    available_hours_per_week: int | None = None,
    target_weeks: int | None = None,
) -> dict[str, Any]:
    available_hours = available_hours_per_week or user_profile.get("available_hours_per_week") or 8
    weeks = target_weeks or user_profile.get("target_weeks") or 4

    gap_analysis = analyze_gap(user_profile, job_requirement)
    ranked_resources = rank_resources(gap_analysis, job_requirement, learning_resources)
    weekly_plan = build_weekly_plan(ranked_resources, available_hours, weeks)
    total_hours = sum(float(item["estimated_hours"]) for item in ranked_resources[: len(weekly_plan) * 3])

    return {
        "user_id": user_profile["user_id"],
        "target_job_id": job_requirement["job_id"],
        "gap_analysis": gap_analysis,
        "recommended_resources": ranked_resources,
        "weekly_plan": weekly_plan,
        "expected_improvement": estimate_improvement(gap_analysis, weeks),
        "estimated_total_hours": round(total_hours, 1),
        "knowledge_base_summary": summarize_knowledge_base(learning_resources, gap_analysis),
        "recommendation_meta": {
            "strategy": "skill_gap + ability_gap + resource_type + time_efficiency + difficulty_fit",
            "score_weights": SCORE_WEIGHTS,
            "confidence_score": estimate_confidence(gap_analysis, learning_resources, ranked_resources),
        },
    }


def analyze_gap(user_profile: dict[str, Any], job_requirement: dict[str, Any]) -> dict[str, Any]:
    user_scores = user_profile["ability_scores"]
    job_scores = job_requirement["ability_scores"]

    dimension_gaps = []
    for dimension in ABILITY_LABELS:
        current_score = int(user_scores.get(dimension, 0))
        expected_score = int(job_scores.get(dimension, 0))
        gap = max(expected_score - current_score, 0)
        dimension_gaps.append(
            {
                "dimension": dimension,
                "dimension_name": ABILITY_LABELS[dimension],
                "current": current_score,
                "expected": expected_score,
                "gap": gap,
            }
        )

    dimension_gaps.sort(key=lambda item: item["gap"], reverse=True)
    for item in dimension_gaps:
        item["severity"] = classify_gap_severity(item["gap"])

    user_skills = {normalize_skill_name(skill["name"]) for skill in user_profile.get("skills", [])}
    missing_skills = [
        {
            "id": skill["id"],
            "name": skill["name"],
            "importance": skill.get("importance", 1),
            "severity": "high" if int(skill.get("importance", 1)) >= 5 else "medium",
        }
        for skill in job_requirement.get("required_skills", [])
        if normalize_skill_name(skill["name"]) not in user_skills
    ]
    avg_gap = sum(item["gap"] for item in dimension_gaps) / max(len(dimension_gaps), 1)

    return {
        "top_gap_dimension": dimension_gaps[0]["dimension"] if dimension_gaps else None,
        "top_gap_dimension_name": dimension_gaps[0]["dimension_name"] if dimension_gaps else None,
        "missing_skills": missing_skills,
        "missing_skill_count": len(missing_skills),
        "readiness_score": max(0, round(100 - avg_gap, 2)),
        "dimension_gaps": dimension_gaps,
    }


def rank_resources(
    gap_analysis: dict[str, Any],
    job_requirement: dict[str, Any],
    learning_resources: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    missing_skills = {
        normalize_skill_name(skill["name"]): skill for skill in gap_analysis.get("missing_skills", [])
    }
    required_skills = {
        normalize_skill_name(skill["name"]): skill for skill in job_requirement.get("required_skills", [])
    }
    gaps_by_dimension = {
        item["dimension"]: item["gap"] for item in gap_analysis.get("dimension_gaps", [])
    }
    user_level = infer_user_level(gap_analysis)

    scored_resources = []
    for resource in learning_resources:
        score = score_resource(resource, missing_skills, required_skills, gaps_by_dimension, user_level)
        if score.priority_score > 0:
            scored_resources.append(score)

    scored_resources.sort(key=lambda item: item.priority_score, reverse=True)
    ranked = [
        {
            "resource_id": score.resource["id"],
            "title": score.resource["title"],
            "type": score.resource["type"],
            "url": score.resource.get("url"),
            "target_ability": score.resource["target_ability"],
            "target_ability_name": ABILITY_LABELS.get(score.resource["target_ability"], score.resource["target_ability"]),
            "estimated_hours": float(score.resource["estimated_hours"]),
            "difficulty": score.resource["difficulty"],
            "priority_score": score.priority_score,
            "reason": score.reason,
            "fit_level": classify_resource_fit(score.priority_score),
            "score_detail": score.score_detail,
            "learning_objective": build_learning_objective(score.resource),
            "knowledge_tags": score.resource.get("knowledge_tags", []),
            "matched_skills": [
                skill["name"]
                for skill in score.resource.get("skills", [])
                if normalize_skill_name(skill["name"]) in missing_skills
                or normalize_skill_name(skill["name"]) in required_skills
            ],
        }
        for score in scored_resources
    ]
    return diversify_ranked_resources(ranked)


def score_resource(
    resource: dict[str, Any],
    missing_skills: dict[str, dict[str, Any]],
    required_skills: dict[str, dict[str, Any]],
    gaps_by_dimension: dict[str, int],
    user_level: int,
) -> ResourceScore:
    resource_skills = resource.get("skills", [])
    missing_hits = [
        skill for skill in resource_skills if normalize_skill_name(skill["name"]) in missing_skills
    ]
    required_hits = [
        skill for skill in resource_skills if normalize_skill_name(skill["name"]) in required_skills
    ]

    skill_score = 0.0
    for skill in missing_hits:
        key = normalize_skill_name(skill["name"])
        importance = missing_skills[key].get("importance", 1)
        weight = float(skill.get("weight", 1))
        skill_score += (importance / 5) * weight
    for skill in required_hits:
        key = normalize_skill_name(skill["name"])
        importance = required_skills[key].get("importance", 1)
        weight = float(skill.get("weight", 1))
        skill_score += 0.25 * (importance / 5) * weight

    skill_score = min(skill_score, 1.0)
    target_ability = resource["target_ability"]
    dimension_score = min(gaps_by_dimension.get(target_ability, 0) / 35, 1.0)
    estimated_hours = max(float(resource["estimated_hours"]), 0.5)
    time_score = min(6 / estimated_hours, 1.0)
    type_score = ABILITY_RESOURCE_TYPE_WEIGHTS.get(target_ability, {}).get(resource["type"], 0.55)
    difficulty_score = score_difficulty_fit(resource["difficulty"], user_level)

    if not missing_hits and not required_hits and dimension_score <= 0:
        return ResourceScore(
            resource=resource,
            priority_score=0,
            reason="未命中当前能力差距或岗位技能要求",
            score_detail={},
        )

    priority = round(
        (SCORE_WEIGHTS["skill_coverage"] * skill_score)
        + (SCORE_WEIGHTS["ability_gap"] * dimension_score)
        + (SCORE_WEIGHTS["resource_type"] * type_score)
        + (SCORE_WEIGHTS["time_efficiency"] * time_score)
        + (SCORE_WEIGHTS["difficulty_fit"] * difficulty_score),
        4,
    )
    reasons = []
    if missing_hits:
        reasons.append("命中缺失技能 " + "、".join(skill["name"] for skill in missing_hits[:3]))
    elif required_hits:
        reasons.append("覆盖目标岗位要求技能 " + "、".join(skill["name"] for skill in required_hits[:3]))
    if dimension_score > 0:
        reasons.append(f"补齐{ABILITY_LABELS.get(target_ability, target_ability)}短板")
    if type_score >= 0.9:
        reasons.append("资源类型与短板维度匹配度高")
    if estimated_hours <= 6:
        reasons.append("预计耗时较短")

    return ResourceScore(
        resource=resource,
        priority_score=priority,
        reason="，且".join(reasons),
        score_detail={
            "skill_coverage": round(skill_score, 4),
            "ability_gap": round(dimension_score, 4),
            "resource_type": round(type_score, 4),
            "time_efficiency": round(time_score, 4),
            "difficulty_fit": round(difficulty_score, 4),
        },
    )


def build_weekly_plan(
    ranked_resources: list[dict[str, Any]],
    available_hours_per_week: int,
    target_weeks: int,
) -> list[dict[str, Any]]:
    weekly_plan = []
    remaining = list(ranked_resources)

    for week in range(1, target_weeks + 1):
        week_hours = 0.0
        tasks = []

        while remaining and week_hours + float(remaining[0]["estimated_hours"]) <= available_hours_per_week:
            resource = remaining.pop(0)
            week_hours += float(resource["estimated_hours"])
            tasks.append(
                {
                    "resource_id": resource["resource_id"],
                    "title": resource["title"],
                    "task_content": f"完成《{resource['title']}》",
                    "estimated_hours": float(resource["estimated_hours"]),
                    "target_ability": resource["target_ability"],
                    "target_ability_name": resource["target_ability_name"],
                }
            )

        if not tasks and remaining:
            resource = remaining.pop(0)
            week_hours += float(resource["estimated_hours"])
            tasks.append(
                {
                    "resource_id": resource["resource_id"],
                    "title": resource["title"],
                    "task_content": f"分阶段完成《{resource['title']}》",
                    "estimated_hours": float(resource["estimated_hours"]),
                    "target_ability": resource["target_ability"],
                    "target_ability_name": resource["target_ability_name"],
                }
            )

        if not tasks:
            break

        focus_dimension = infer_week_focus_dimension(tasks)
        weekly_plan.append(
            {
                "week": week,
                "theme": f"第 {week} 周：聚焦{ABILITY_LABELS.get(focus_dimension, '核心能力')}提升",
                "focus_dimension": focus_dimension,
                "focus_dimension_name": ABILITY_LABELS.get(focus_dimension, "核心能力"),
                "tasks": tasks,
                "milestone": build_week_milestone(focus_dimension),
                "review_task": "复盘本周产出，记录掌握技能、项目证据和仍需补齐的问题",
                "estimated_hours": round(week_hours, 1),
            }
        )

    return weekly_plan


def estimate_improvement(gap_analysis: dict[str, Any], target_weeks: int) -> str:
    total_gap = sum(item["gap"] for item in gap_analysis.get("dimension_gaps", []))
    if total_gap >= 80:
        lower, upper = 10, 18
    elif total_gap >= 50:
        lower, upper = 8, 15
    else:
        lower, upper = 5, 10
    week_bonus = min(max(target_weeks - 4, 0), 4)
    return f"完成 {target_weeks} 周学习后，岗位匹配度预计提升 {lower + week_bonus}%-{upper + week_bonus}%"


def normalize_skill_name(name: str) -> str:
    return name.strip().replace("-", " ").replace("_", " ").lower()


def classify_gap_severity(gap: int) -> str:
    if gap >= 30:
        return "critical"
    if gap >= 18:
        return "high"
    if gap >= 8:
        return "medium"
    return "low"


def infer_user_level(gap_analysis: dict[str, Any]) -> int:
    readiness = float(gap_analysis.get("readiness_score", 60))
    if readiness >= 78:
        return 3
    if readiness >= 62:
        return 2
    return 1


def score_difficulty_fit(difficulty: str, user_level: int) -> float:
    resource_level = DIFFICULTY_LEVELS.get(difficulty, 1)
    distance = abs(resource_level - user_level)
    if distance == 0:
        return 1.0
    if distance == 1:
        return 0.75
    return 0.45


def classify_resource_fit(score: float) -> str:
    if score >= 0.82:
        return "strong"
    if score >= 0.65:
        return "good"
    if score >= 0.45:
        return "normal"
    return "weak"


def build_learning_objective(resource: dict[str, Any]) -> str:
    ability_name = ABILITY_LABELS.get(resource["target_ability"], resource["target_ability"])
    skill_names = [skill["name"] for skill in resource.get("skills", [])[:3]]
    if skill_names:
        return f"围绕{ability_name}提升，重点掌握{'、'.join(skill_names)}"
    return f"围绕{ability_name}提升，完成资源学习与输出沉淀"


def diversify_ranked_resources(resources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Avoid returning only one resource type at the top of the list."""

    selected = []
    remaining = list(resources)
    type_counter: dict[str, int] = {}

    while remaining:
        picked_index = 0
        for index, resource in enumerate(remaining):
            if type_counter.get(resource["type"], 0) < 2:
                picked_index = index
                break
        picked = remaining.pop(picked_index)
        type_counter[picked["type"]] = type_counter.get(picked["type"], 0) + 1
        selected.append(picked)

    return selected


def infer_week_focus_dimension(tasks: list[dict[str, Any]]) -> str:
    dimension_hours: dict[str, float] = {}
    for task in tasks:
        dimension = task.get("target_ability", "professional_skill")
        dimension_hours[dimension] = dimension_hours.get(dimension, 0) + float(task.get("estimated_hours", 0))
    if not dimension_hours:
        return "professional_skill"
    return max(dimension_hours.items(), key=lambda item: item[1])[0]


def build_week_milestone(focus_dimension: str) -> str:
    milestones = {
        "professional_skill": "能完成对应技能练习，并说明关键概念和常见业务场景",
        "project_experience": "能产出一个可展示的小项目、代码片段或项目复盘记录",
        "communication": "能用 STAR 结构讲清一个项目经历，并完成一轮模拟表达练习",
        "learning_ability": "能总结学习笔记，形成可复用的知识清单和下一步计划",
        "pressure_resistance": "能完成限时练习或故障复盘，说明高压场景下的问题定位与推进策略",
    }
    return milestones.get(focus_dimension, "能结合目标岗位要求说明本周学习内容")


def summarize_knowledge_base(
    learning_resources: list[dict[str, Any]],
    gap_analysis: dict[str, Any],
) -> dict[str, Any]:
    type_distribution: dict[str, int] = {}
    ability_distribution: dict[str, int] = {}
    skill_coverage = {normalize_skill_name(skill["name"]): 0 for skill in gap_analysis.get("missing_skills", [])}

    for resource in learning_resources:
        type_distribution[resource["type"]] = type_distribution.get(resource["type"], 0) + 1
        ability = resource.get("target_ability", "professional_skill")
        ability_distribution[ability] = ability_distribution.get(ability, 0) + 1
        for skill in resource.get("skills", []):
            key = normalize_skill_name(skill["name"])
            if key in skill_coverage:
                skill_coverage[key] += 1

    return {
        "resource_count": len(learning_resources),
        "resource_type_distribution": type_distribution,
        "ability_distribution": ability_distribution,
        "missing_skill_coverage": skill_coverage,
        "covered_missing_skill_count": sum(1 for count in skill_coverage.values() if count > 0),
    }


def estimate_confidence(
    gap_analysis: dict[str, Any],
    learning_resources: list[dict[str, Any]],
    ranked_resources: list[dict[str, Any]],
) -> float:
    if not learning_resources:
        return 0.0
    missing_count = max(int(gap_analysis.get("missing_skill_count", 0)), 1)
    covered_count = summarize_knowledge_base(learning_resources, gap_analysis)["covered_missing_skill_count"]
    coverage = covered_count / missing_count
    recommendation_depth = min(len(ranked_resources) / 8, 1.0)
    return round((coverage * 0.7) + (recommendation_depth * 0.3), 4)
