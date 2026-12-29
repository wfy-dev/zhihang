from __future__ import annotations

from typing import Any

from .job_requirement_repository import fetch_job_requirement_profile


RESOURCE_TYPE_ALIASES = {
    "micro_course": {"course", "video"},
    "micro_course_video": {"course", "video"},
    "interview_experience": {"interview"},
    "practice": {"exercise"},
    "practice_question": {"exercise"},
    "hands_on_project": {"project"},
    "practical_project": {"project"},
}

ABILITY_COLUMNS = (
    "professional_skill",
    "project_experience",
    "communication",
    "learning_ability",
    "pressure_resilience",
)


def fetch_learning_users(conn: Any) -> list[dict[str, Any]]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                u.user_id AS id,
                u.username,
                u.email,
                p.desired_job_title AS target_position
            FROM users u
            LEFT JOIN job_seeker_profiles p ON p.user_id = u.user_id
            WHERE u.role_type = 'job_seeker'
            ORDER BY u.user_id
            """
        )
        return list(cur.fetchall())


def fetch_learning_jobs(conn: Any) -> list[dict[str, Any]]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                j.job_id AS id,
                j.title,
                c.name AS company,
                j.category,
                j.description,
                j.requirements,
                j.city
            FROM jobs j
            LEFT JOIN companies c ON c.company_id = j.company_id
            WHERE j.deleted_at IS NULL
            ORDER BY j.job_id
            """
        )
        return list(cur.fetchall())


def fetch_learning_knowledge_base(
    conn: Any,
    skill: str | None = None,
    resource_type: str | None = None,
    difficulty: str | None = None,
) -> list[dict[str, Any]]:
    resources = fetch_learning_resources(conn)

    if skill:
        skill_key = normalize_skill_name(skill)
        resources = [
            resource
            for resource in resources
            if skill_key in {normalize_skill_name(item["name"]) for item in resource.get("skills", [])}
            or skill_key in {normalize_skill_name(tag) for tag in resource.get("knowledge_tags", [])}
        ]
    if resource_type:
        allowed_types = RESOURCE_TYPE_ALIASES.get(resource_type, {resource_type})
        resources = [
            resource
            for resource in resources
            if resource["type"] in allowed_types or resource.get("resource_category") == resource_type
        ]
    if difficulty:
        resources = [resource for resource in resources if resource["difficulty"] == normalize_difficulty(difficulty)]

    return resources


def fetch_learning_context(conn: Any, user_id: int, target_job_id: int) -> dict[str, Any]:
    return {
        "user_profile": fetch_user_profile(conn, user_id),
        "job_requirement": fetch_job_requirement(conn, target_job_id),
        "learning_resources": fetch_learning_resources(conn),
    }


def fetch_user_profile(conn: Any, user_id: int) -> dict[str, Any]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                u.user_id,
                u.username,
                p.desired_job_title,
                p.desired_city,
                ar.skill_score,
                ar.communication_score,
                ar.project_score,
                ar.learning_score,
                ar.pressure_score
            FROM users u
            LEFT JOIN job_seeker_profiles p ON p.user_id = u.user_id
            LEFT JOIN LATERAL (
                SELECT *
                FROM ability_radar radar
                WHERE radar.user_id = u.user_id
                ORDER BY radar.snapshot_time DESC, radar.radar_id DESC
                LIMIT 1
            ) ar ON TRUE
            WHERE u.user_id = %s AND u.role_type = 'job_seeker'
            """,
            (user_id,),
        )
        row = cur.fetchone()
        if row is None:
            raise LookupError(f"求职者用户不存在：user_id={user_id}")

        cur.execute(
            """
            SELECT COALESCE(rp.skills, r.parsed_data -> 'skills', '[]'::jsonb) AS skills
            FROM resumes r
            LEFT JOIN resume_parsed rp ON rp.resume_id = r.resume_id
            WHERE r.user_id = %s AND r.deleted_at IS NULL
            ORDER BY r.is_default DESC, r.updated_at DESC, r.resume_id DESC
            LIMIT 1
            """,
            (user_id,),
        )
        skill_row = cur.fetchone()

        cur.execute(
            """
            SELECT skill_id AS id, skill_name AS name, category, mastery_score
            FROM user_skill_masteries
            WHERE user_id = %s
            ORDER BY mastery_score DESC, updated_at DESC, mastery_id DESC
            """,
            (user_id,),
        )
        mastery_rows = list(cur.fetchall())

    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "target_position": row.get("desired_job_title"),
        "available_hours_per_week": 8,
        "target_weeks": 4,
        "ability_scores": {
            "professional_skill": int(row.get("skill_score") or 50),
            "project_experience": int(row.get("project_score") or 50),
            "communication": int(row.get("communication_score") or 50),
            "learning_ability": int(row.get("learning_score") or 50),
            "pressure_resistance": int(row.get("pressure_score") or 50),
        },
        "skills": merge_user_skills(
            normalize_mastery_skills(mastery_rows),
            normalize_profile_skills(skill_row["skills"] if skill_row else []),
        ),
    }


def fetch_job_requirement(conn: Any, target_job_id: int) -> dict[str, Any]:
    profile = fetch_job_requirement_profile(conn, target_job_id)
    return {
        "job_id": profile["job_id"],
        "title": profile["title"],
        "company": profile.get("company_name"),
        "category": profile.get("category"),
        "description": profile.get("description"),
        "requirements": profile.get("requirements"),
        "ability_scores": profile["ability_expectations"],
        "ability_source": profile.get("source"),
        "ability_confidence": profile.get("confidence"),
        "required_skills": [
            {
                "id": skill["skill_id"],
                "name": skill["skill_name"],
                "category": skill.get("category"),
                "importance": skill.get("importance", 1),
            }
            for skill in profile.get("required_skills", [])
        ],
        "skill_tree": profile.get("skill_tree", []),
    }


def fetch_learning_resources(conn: Any) -> list[dict[str, Any]]:
    with conn.cursor() as cur:
        cur.execute("SELECT skill_id AS id, skill_name AS name, category FROM skills ORDER BY skill_id")
        skills = list(cur.fetchall())

        cur.execute(
            """
            SELECT
                resource_id AS id,
                title,
                type,
                url,
                tags,
                difficulty,
                duration_minutes
            FROM learning_resources
            ORDER BY resource_id
            """
        )
        resource_rows = list(cur.fetchall())

    resources = []
    for row in resource_rows:
        resources.append(build_learning_resource_from_row(row, skills))

    resources.extend(fetch_interview_experience_resources(conn, skills))
    resources.extend(fetch_question_bank_resources(conn))
    return resources


def fetch_interview_experience_resources(conn: Any, skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                ie.post_id,
                ie.title,
                ie.company_name,
                ie.job_category,
                ie.summary,
                ie.content,
                ie.likes,
                ie.collects,
                ie.views,
                COALESCE(array_agg(et.tag_name) FILTER (WHERE et.tag_name IS NOT NULL), ARRAY[]::varchar[]) AS tags
            FROM interview_experiences ie
            LEFT JOIN experience_tags et ON et.post_id = ie.post_id
            WHERE ie.deleted_at IS NULL
              AND COALESCE(ie.status, 'pending') <> 'rejected'
            GROUP BY ie.post_id
            ORDER BY ie.is_essence DESC, ie.views DESC, ie.created_at DESC
            """
        )
        rows = list(cur.fetchall())

    resources = []
    for row in rows:
        tags = normalize_tags(row.get("tags"))
        for value in (row.get("job_category"), row.get("company_name"), "interview", "communication"):
            if value:
                tags.append(str(value).strip().lower())
        resources.append(
            {
                "id": 1_000_000 + int(row["post_id"]),
                "source_table": "interview_experiences",
                "source_id": int(row["post_id"]),
                "title": row["title"],
                "type": "interview",
                "resource_category": "interview_experience",
                "url": None,
                "knowledge_tags": dedupe_preserve_order(tags),
                "target_ability": "communication",
                "estimated_hours": 1.5,
                "difficulty": "basic",
                "skills": match_resource_skills(tags, skills),
                "summary": row.get("summary") or _compact_text(row.get("content"), 120),
                "popularity": int(row.get("likes") or 0) + int(row.get("collects") or 0) + int(row.get("views") or 0),
            }
        )
    return resources


def fetch_question_bank_resources(conn: Any) -> list[dict[str, Any]]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                q.question_id,
                q.category,
                q.difficulty,
                q.question_text,
                q.reference_answer,
                q.usage_count,
                COALESCE(
                    jsonb_agg(
                        jsonb_build_object(
                            'id', s.skill_id,
                            'name', s.skill_name,
                            'category', s.category,
                            'weight', 1
                        )
                    ) FILTER (WHERE s.skill_id IS NOT NULL),
                    '[]'::jsonb
                ) AS skills
            FROM question_bank q
            LEFT JOIN question_skills qs ON qs.question_id = q.question_id
            LEFT JOIN skills s ON s.skill_id = qs.skill_id
            GROUP BY q.question_id
            ORDER BY q.usage_count DESC, q.question_id
            """
        )
        rows = list(cur.fetchall())

    resources = []
    for row in rows:
        question_skills = normalize_question_skills(row.get("skills"))
        tags = normalize_tags([row.get("category"), "exercise", "professional_skill"])
        tags.extend(skill["name"] for skill in question_skills)
        difficulty = normalize_question_difficulty(row.get("difficulty"))
        resources.append(
            {
                "id": 2_000_000 + int(row["question_id"]),
                "source_table": "question_bank",
                "source_id": int(row["question_id"]),
                "title": _compact_text(row.get("question_text"), 60),
                "type": "exercise",
                "resource_category": "practice_question",
                "url": None,
                "knowledge_tags": dedupe_preserve_order(tags),
                "target_ability": infer_resource_target_ability(tags, "exercise"),
                "estimated_hours": estimate_question_hours(row.get("difficulty")),
                "difficulty": difficulty,
                "skills": question_skills,
                "summary": _compact_text(row.get("reference_answer"), 120),
                "popularity": int(row.get("usage_count") or 0),
            }
        )
    return resources


def build_learning_resource_from_row(row: dict[str, Any], skills: list[dict[str, Any]]) -> dict[str, Any]:
    tags = normalize_tags(row.get("tags"))
    estimated_hours = round((int(row.get("duration_minutes") or 60) / 60), 1)
    resource_type = str(row["type"])
    return {
        "id": row["id"],
        "source_table": "learning_resources",
        "source_id": int(row["id"]),
        "title": row["title"],
        "type": resource_type,
        "resource_category": classify_resource_category(resource_type),
        "url": row.get("url"),
        "knowledge_tags": tags,
        "target_ability": infer_resource_target_ability(tags, resource_type),
        "estimated_hours": estimated_hours,
        "difficulty": normalize_difficulty(row.get("difficulty")),
        "skills": match_resource_skills(tags, skills),
    }


def save_learning_recommendation(conn: Any, recommendation: dict[str, Any]) -> int:
    gaps = recommendation["gap_analysis"]["dimension_gaps"]
    avg_gap = sum(item["gap"] for item in gaps) / max(len(gaps), 1)
    current_match = max(0, round(100 - avg_gap, 2))
    expected_match = min(100, round(current_match + 15, 2))

    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO study_plans (
                user_id,
                target_job_id,
                current_match_score,
                expected_match_score,
                estimated_weeks,
                status
            )
            VALUES (%s, %s, %s, %s, %s, 'active')
            RETURNING plan_id
            """,
            (
                recommendation["user_id"],
                recommendation["target_job_id"],
                current_match,
                expected_match,
                len(recommendation["weekly_plan"]) or 1,
            ),
        )
        plan_id = int(cur.fetchone()["plan_id"])

        for plan in recommendation["weekly_plan"]:
            for task in plan["tasks"]:
                cur.execute(
                    """
                    INSERT INTO study_plan_tasks (
                        plan_id,
                        week_number,
                        task_type,
                        resource_id,
                        task_desc
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        plan_id,
                        plan["week"],
                        "learning_resource",
                        task.get("resource_id"),
                        task["task_content"],
                    ),
                )

    conn.commit()
    return plan_id


def normalize_profile_skills(raw_skills: Any) -> list[dict[str, Any]]:
    if raw_skills is None:
        return []
    if isinstance(raw_skills, str):
        values = [item.strip() for item in raw_skills.split(",") if item.strip()]
    elif isinstance(raw_skills, list):
        values = raw_skills
    else:
        values = []

    normalized = []
    for index, item in enumerate(values, start=1):
        if isinstance(item, dict):
            name = item.get("name") or item.get("skill_name") or item.get("skill")
        else:
            name = str(item)
        if name:
            normalized.append({"id": index, "name": str(name)})
    return normalized


def normalize_mastery_skills(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "id": int(row["id"] or index),
            "name": str(row["name"]),
            "category": row.get("category"),
            "mastery_score": int(round(float(row.get("mastery_score") or 0))),
        }
        for index, row in enumerate(rows, start=1)
        if row.get("name")
    ]


def merge_user_skills(*skill_groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    merged: list[dict[str, Any]] = []
    seen = set()
    for skills in skill_groups:
        for skill in skills:
            name = skill.get("name")
            if not name:
                continue
            key = normalize_skill_name(str(name))
            if key in seen:
                continue
            seen.add(key)
            merged.append(skill)
    return merged


def normalize_tags(raw_tags: Any) -> list[str]:
    if raw_tags is None:
        return []
    if isinstance(raw_tags, str):
        return [item.strip().lower() for item in raw_tags.split(",") if item.strip()]
    if isinstance(raw_tags, list):
        return [str(item).strip().lower() for item in raw_tags if str(item).strip()]
    return []


def normalize_difficulty(value: Any) -> str:
    mapping = {
        "beginner": "basic",
        "basic": "basic",
        "intermediate": "intermediate",
        "advanced": "advanced",
    }
    return mapping.get(str(value or "basic").lower(), "basic")


def normalize_question_difficulty(value: Any) -> str:
    try:
        level = int(value or 1)
    except (TypeError, ValueError):
        level = 1
    if level <= 1:
        return "basic"
    if level == 2:
        return "intermediate"
    return "advanced"


def estimate_question_hours(value: Any) -> float:
    try:
        level = int(value or 1)
    except (TypeError, ValueError):
        level = 1
    return round(max(30, min(level, 4) * 30) / 60, 1)


def classify_resource_category(resource_type: str) -> str:
    if resource_type in {"course", "video"}:
        return "micro_course_video"
    if resource_type == "interview":
        return "interview_experience"
    if resource_type == "exercise":
        return "practice_question"
    if resource_type == "project":
        return "hands_on_project"
    return resource_type


def normalize_question_skills(raw_skills: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_skills, list):
        return []
    normalized = []
    for item in raw_skills:
        if not isinstance(item, dict) or item.get("id") is None:
            continue
        normalized.append(
            {
                "id": int(item["id"]),
                "name": str(item.get("name") or ""),
                "category": item.get("category"),
                "weight": float(item.get("weight") or 1),
            }
        )
    return normalized


def dedupe_preserve_order(values: list[str]) -> list[str]:
    seen = set()
    result = []
    for value in values:
        key = normalize_skill_name(str(value))
        if key and key not in seen:
            seen.add(key)
            result.append(str(value))
    return result


def _compact_text(value: Any, max_length: int) -> str:
    text = " ".join(str(value or "").split())
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def match_resource_skills(tags: list[str], skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    matched = []
    normalized_tags = {normalize_skill_name(tag) for tag in tags}
    for skill in skills:
        if normalize_skill_name(skill["name"]) in normalized_tags:
            matched.append(
                {
                    "id": skill["id"],
                    "name": skill["name"],
                    "category": skill.get("category"),
                    "weight": 1,
                }
            )
    return matched


def infer_resource_target_ability(tags: list[str], resource_type: str) -> str:
    for ability in ABILITY_COLUMNS:
        if ability in tags:
            return ability
    if resource_type == "project":
        return "project_experience"
    if resource_type == "interview":
        return "communication"
    return "professional_skill"


def infer_job_ability_scores(job: dict[str, Any], required_skills: list[dict[str, Any]]) -> dict[str, int]:
    category = str(job.get("category") or "").lower()
    requirements = str(job.get("requirements") or "").lower()
    must_skill_count = sum(1 for item in required_skills if int(item.get("importance") or 1) >= 5)

    scores = {
        "professional_skill": 82 + min(must_skill_count, 4),
        "project_experience": 76,
        "communication": 70,
        "learning_ability": 76,
        "pressure_resilience": 74,
    }

    if any(keyword in category + requirements for keyword in ("算法", "ai", "机器学习", "数据")):
        scores["professional_skill"] += 3
        scores["learning_ability"] += 4
    if any(keyword in category + requirements for keyword in ("产品", "售前", "hr", "运营")):
        scores["communication"] += 8
        scores["pressure_resilience"] += 4
    if any(keyword in category + requirements for keyword in ("后端", "开发", "工程", "云", "运维")):
        scores["project_experience"] += 5

    return {key: min(value, 95) for key, value in scores.items()}


def normalize_skill_name(name: str) -> str:
    return name.strip().replace("-", " ").replace("_", " ").lower()
