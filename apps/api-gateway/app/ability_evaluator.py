from __future__ import annotations

import re
from typing import Any

from .models import AbilityEvaluationResponse, AbilityScores, ResumeProfile, SkillMasteryItem


ACTION_WORDS = (
    "负责",
    "设计",
    "开发",
    "实现",
    "优化",
    "上线",
    "部署",
    "维护",
    "重构",
    "搭建",
    "主导",
    "参与",
)
RESULT_WORDS = ("提升", "降低", "减少", "增长", "支撑", "并发", "性能", "稳定", "落地", "交付")
COMMUNICATION_WORDS = ("沟通", "协作", "汇报", "对接", "团队", "推动", "协调", "文档", "表达")
LEARNING_WORDS = ("自学", "学习", "调研", "掌握", "复盘", "成长", "证书", "竞赛", "开源")
PRESSURE_WORDS = ("高并发", "压测", "故障", "紧急", "上线", "值班", "抗压", "挑战", "复杂", "性能")

SKILL_CATEGORY_HINTS: dict[str, tuple[str, ...]] = {
    "backend": ("python", "java", "go", "spring", "fastapi", "django", "mysql", "postgresql", "redis", "api"),
    "frontend": ("vue", "react", "javascript", "typescript", "html", "css", "element"),
    "ai": ("机器学习", "深度学习", "pytorch", "tensorflow", "算法", "nlp", "llm", "ai"),
    "devops": ("docker", "kubernetes", "linux", "nginx", "ci", "cd", "运维"),
    "data": ("sql", "pandas", "spark", "hadoop", "数据分析", "bi"),
    "product": ("产品", "axure", "需求", "原型", "用户研究"),
}

LEVELS = (
    (80, "熟练"),
    (60, "熟悉"),
    (40, "了解"),
    (0, "未体现"),
)


def evaluate_resume_profile(
    profile: ResumeProfile,
    *,
    user_id: int | None = None,
    skill_catalog: list[dict[str, Any]] | None = None,
) -> AbilityEvaluationResponse:
    normalized_skills = _normalize_skills(profile.skills)
    raw_text = profile.raw_text or ""
    project_text = "\n".join(
        " ".join([project.name, project.role, project.highlights]).strip()
        for project in profile.projects
    )
    full_text = "\n".join([raw_text, project_text, profile.target_role or ""])
    action_hits = _count_keywords(full_text, ACTION_WORDS)
    result_hits = _count_keywords(full_text, RESULT_WORDS)
    project_count = len([project for project in profile.projects if project.name or project.highlights])
    education_score = _education_score(profile)
    matched_catalog_count = _matched_catalog_count(normalized_skills, skill_catalog or [])

    scores = AbilityScores(
        professional_skill=_clamp_score(
            38
            + len(normalized_skills) * 5
            + matched_catalog_count * 2
            + _skills_in_projects(normalized_skills, project_text) * 3
            + _count_keywords(full_text, ("后端", "前端", "算法", "数据", "工程", "开发")) * 2
        ),
        project_experience=_clamp_score(
            34
            + project_count * 12
            + min(len(project_text) // 45, 12)
            + action_hits * 3
            + result_hits * 4
        ),
        communication=_clamp_score(
            42
            + _profile_completeness(profile) * 4
            + min(project_count * 4, 12)
            + _count_keywords(full_text, COMMUNICATION_WORDS) * 5
            + min(len(project_text) // 90, 8)
        ),
        learning_ability=_clamp_score(
            40
            + education_score
            + min(len(normalized_skills) * 2, 20)
            + _count_keywords(full_text, LEARNING_WORDS) * 5
            + min(project_count * 3, 12)
            + _skill_breadth_bonus(normalized_skills)
        ),
        pressure_resilience=_clamp_score(
            36
            + _count_keywords(full_text, PRESSURE_WORDS) * 8
            + min(project_count * 4, 16)
            + min((action_hits + result_hits) * 2, 18)
        ),
    )

    skill_masteries = [
        _build_skill_mastery(skill, profile, skill_catalog or [])
        for skill in normalized_skills
    ]
    skill_masteries.sort(key=lambda item: item.mastery_score, reverse=True)

    return AbilityEvaluationResponse(
        user_id=user_id,
        ability_scores=scores,
        skill_masteries=skill_masteries,
        summary=_build_summary(scores, skill_masteries),
    )


def ability_scores_to_radar_payload(scores: AbilityScores) -> dict[str, int]:
    return {
        "skill_score": scores.professional_skill,
        "communication_score": scores.communication,
        "project_score": scores.project_experience,
        "learning_score": scores.learning_ability,
        "pressure_score": scores.pressure_resilience,
    }


def _build_skill_mastery(
    skill: str,
    profile: ResumeProfile,
    skill_catalog: list[dict[str, Any]],
) -> SkillMasteryItem:
    full_text = "\n".join(
        [
            profile.raw_text or "",
            "\n".join(f"{item.name} {item.role} {item.highlights}" for item in profile.projects),
        ]
    )
    normalized_full_text = _normalize_text(full_text)
    normalized_skill = _normalize_text(skill)
    evidence: list[str] = ["技能标签命中"]
    score = 42

    occurrences = normalized_full_text.count(normalized_skill)
    if occurrences > 0:
        score += 12
        evidence.append("简历正文出现")
    if occurrences >= 2:
        score += min(occurrences * 3, 12)
        evidence.append("多处重复体现")
    if _skill_in_projects(skill, profile.projects):
        score += 22
        evidence.append("项目经历中出现")
    if _near_action_word(skill, full_text):
        score += 12
        evidence.append("与实战动作词共同出现")
    if profile.target_role and _skill_matches_role(skill, profile.target_role):
        score += 8
        evidence.append("与目标岗位方向匹配")

    score = _clamp_score(score, minimum=35)
    return SkillMasteryItem(
        skill=skill,
        category=_resolve_skill_category(skill, skill_catalog),
        mastery_score=score,
        mastery_level=_level_for_score(score),
        evidence=evidence,
    )


def _normalize_skills(raw_skills: list[str]) -> list[str]:
    cleaned: list[str] = []
    seen: set[str] = set()
    for item in raw_skills:
        skill = re.sub(r"^(技能|skills?|技术栈)\s*[:：]\s*", "", str(item).strip(), flags=re.IGNORECASE)
        skill = skill.strip(" ,，、/|；;")
        if not skill:
            continue
        key = _normalize_text(skill)
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(skill)
    return cleaned[:30]


def _normalize_text(value: str) -> str:
    return re.sub(r"[\s_\-:/：,，、；;|]+", "", value.strip().lower())


def _count_keywords(text: str, keywords: tuple[str, ...]) -> int:
    lowered = text.lower()
    return sum(lowered.count(keyword.lower()) for keyword in keywords)


def _profile_completeness(profile: ResumeProfile) -> int:
    checks = [
        profile.name,
        profile.phone,
        profile.email,
        profile.city,
        profile.target_role,
        profile.target_salary,
        profile.skills,
        profile.educations,
        profile.projects,
    ]
    return sum(1 for item in checks if item)


def _education_score(profile: ResumeProfile) -> int:
    degree_text = " ".join(item.degree for item in profile.educations).lower()
    if any(keyword in degree_text for keyword in ("博士", "phd")):
        return 18
    if any(keyword in degree_text for keyword in ("硕士", "master")):
        return 15
    if any(keyword in degree_text for keyword in ("本科", "学士", "bachelor")):
        return 12
    if any(keyword in degree_text for keyword in ("大专", "college")):
        return 8
    return 5 if profile.educations else 0


def _skills_in_projects(skills: list[str], project_text: str) -> int:
    normalized_project_text = _normalize_text(project_text)
    return sum(1 for skill in skills if _normalize_text(skill) in normalized_project_text)


def _skill_in_projects(skill: str, projects: list[Any]) -> bool:
    normalized_skill = _normalize_text(skill)
    for project in projects:
        text = _normalize_text(" ".join([project.name, project.role, project.highlights]))
        if normalized_skill in text:
            return True
    return False


def _near_action_word(skill: str, text: str) -> bool:
    normalized_skill = re.escape(skill)
    action_pattern = "|".join(re.escape(word) for word in ACTION_WORDS)
    return bool(
        re.search(rf"({normalized_skill}).{{0,30}}({action_pattern})|({action_pattern}).{{0,30}}({normalized_skill})", text, re.IGNORECASE)
    )


def _skill_matches_role(skill: str, role: str) -> bool:
    category = _resolve_skill_category(skill, [])
    if category is None:
        return False
    role_key = _normalize_text(role)
    role_hints = {
        "backend": ("后端", "服务端", "开发", "工程"),
        "frontend": ("前端", "web", "页面", "开发"),
        "ai": ("算法", "人工智能", "机器学习", "ai"),
        "devops": ("运维", "云", "部署", "sre"),
        "data": ("数据", "分析", "bi"),
        "product": ("产品", "运营"),
    }
    return any(_normalize_text(hint) in role_key for hint in role_hints.get(category, (category,)))


def _skill_breadth_bonus(skills: list[str]) -> int:
    categories = {_resolve_skill_category(skill, []) for skill in skills}
    categories.discard(None)
    return min(len(categories) * 3, 12)


def _matched_catalog_count(skills: list[str], skill_catalog: list[dict[str, Any]]) -> int:
    catalog_keys = {_normalize_text(str(item.get("skill_name") or item.get("name") or "")) for item in skill_catalog}
    return sum(1 for skill in skills if _normalize_text(skill) in catalog_keys)


def _resolve_skill_category(skill: str, skill_catalog: list[dict[str, Any]]) -> str | None:
    key = _normalize_text(skill)
    for item in skill_catalog:
        name = str(item.get("skill_name") or item.get("name") or "")
        if _normalize_text(name) == key:
            category = item.get("category")
            return str(category) if category else None
    for category, hints in SKILL_CATEGORY_HINTS.items():
        if any(_normalize_text(hint) in key or key in _normalize_text(hint) for hint in hints):
            return category
    return None


def _level_for_score(score: int) -> str:
    for threshold, label in LEVELS:
        if score >= threshold:
            return label
    return "未体现"


def _build_summary(scores: AbilityScores, skill_masteries: list[SkillMasteryItem]) -> str:
    score_map = {
        "专业技能": scores.professional_skill,
        "项目经验": scores.project_experience,
        "沟通表达": scores.communication,
        "学习能力": scores.learning_ability,
        "抗压能力": scores.pressure_resilience,
    }
    strongest = max(score_map.items(), key=lambda item: item[1])
    weakest = min(score_map.items(), key=lambda item: item[1])
    top_skills = "、".join(item.skill for item in skill_masteries[:3]) or "暂无明确技能"
    return f"优势维度为{strongest[0]}（{strongest[1]}），短板维度为{weakest[0]}（{weakest[1]}）。当前较明确的技能包括：{top_skills}。"


def _clamp_score(value: int | float, minimum: int = 0, maximum: int = 100) -> int:
    return max(minimum, min(maximum, int(round(value))))
