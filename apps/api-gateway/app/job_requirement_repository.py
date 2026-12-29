from __future__ import annotations

from typing import Any


ABILITY_SCORE_COLUMNS = {
    "professional_skill": "professional_skill_score",
    "project_experience": "project_experience_score",
    "communication": "communication_score",
    "learning_ability": "learning_ability_score",
    "pressure_resistance": "pressure_resistance_score",
}


def fetch_job_requirement_profile(conn: Any, job_id: int) -> dict[str, Any]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                j.job_id,
                j.title,
                c.name AS company_name,
                j.category,
                j.description,
                j.requirements,
                j.experience_required
            FROM jobs j
            LEFT JOIN companies c ON c.company_id = j.company_id
            WHERE j.job_id = %s
              AND j.deleted_at IS NULL
            LIMIT 1
            """,
            (job_id,),
        )
        job = cur.fetchone()
        if job is None:
            raise LookupError(f"job not found: job_id={job_id}")

        required_skills = _fetch_required_skills(cur, job_id)
        requirement = _fetch_stored_requirement(cur, job_id)

        if requirement is None:
            ability_expectations, confidence = infer_job_ability_expectations(job, required_skills)
            source = "rule"
            _upsert_job_ability_requirement(cur, job_id, ability_expectations, source, confidence)
            conn.commit()
        else:
            ability_expectations = _ability_expectations_from_row(requirement)
            source = str(requirement.get("source") or "manual")
            confidence = float(requirement.get("confidence") or 1)

    return {
        "job_id": job["job_id"],
        "title": job["title"],
        "company_name": job.get("company_name"),
        "category": job.get("category"),
        "description": job.get("description"),
        "requirements": job.get("requirements"),
        "ability_expectations": ability_expectations,
        "required_skills": required_skills,
        "skill_tree": build_skill_tree(required_skills),
        "source": source,
        "confidence": round(confidence, 2),
    }


def infer_job_ability_expectations(
    job: dict[str, Any],
    required_skills: list[dict[str, Any]],
) -> tuple[dict[str, int], float]:
    text = " ".join(
        str(job.get(key) or "")
        for key in ("title", "category", "description", "requirements")
    ).lower()
    must_count = sum(1 for item in required_skills if item.get("is_must"))
    skill_count = len(required_skills)

    scores = {
        "professional_skill": 76 + min(must_count * 3, 12) + min(skill_count, 6),
        "project_experience": 72,
        "communication": 68,
        "learning_ability": 74,
        "pressure_resistance": 70,
    }

    if _has_any(text, ("backend", "frontend", "fullstack", "algorithm", "ai", "data", "python", "java", "工程", "开发", "算法", "数据")):
        scores["professional_skill"] += 5
        scores["learning_ability"] += 3
    if _has_any(text, ("project", "architecture", "system", "delivery", "项目", "架构", "系统", "落地", "交付", "实战")):
        scores["project_experience"] += 7
    if _has_any(text, ("product", "sales", "hr", "operation", "client", "communication", "产品", "销售", "运营", "客户", "沟通", "协作")):
        scores["communication"] += 9
    if _has_any(text, ("learn", "research", "innovation", "llm", "machine learning", "学习", "研究", "创新", "大模型", "机器学习")):
        scores["learning_ability"] += 6
    if _has_any(text, ("high concurrency", "production", "online", "urgent", "pressure", "高并发", "线上", "稳定性", "抗压", "紧急")):
        scores["pressure_resistance"] += 8
        scores["project_experience"] += 3

    if _has_any(str(job.get("experience_required") or "").lower(), ("3", "5", "senior", "资深")):
        scores["project_experience"] += 4
        scores["pressure_resistance"] += 3

    clamped_scores = {key: max(0, min(95, int(value))) for key, value in scores.items()}
    confidence = 0.6
    if job.get("requirements"):
        confidence += 0.08
    if job.get("description"):
        confidence += 0.05
    if required_skills:
        confidence += min(0.14, 0.03 + skill_count * 0.015)
    if must_count:
        confidence += min(0.08, must_count * 0.02)

    return clamped_scores, min(confidence, 0.88)


def build_skill_tree(required_skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for skill in required_skills:
        category = str(skill.get("category") or "uncategorized")
        grouped.setdefault(category, []).append(skill)

    return [
        {
            "category": category,
            "skills": sorted(skills, key=lambda item: (-int(item["importance"]), item["skill_name"])),
        }
        for category, skills in sorted(grouped.items(), key=lambda item: item[0])
    ]


def _fetch_required_skills(cur: Any, job_id: int) -> list[dict[str, Any]]:
    cur.execute(
        """
        SELECT
            s.skill_id,
            s.skill_name,
            s.category,
            js.is_must,
            CASE WHEN js.is_must THEN 5 ELSE 3 END AS importance
        FROM job_skills js
        JOIN skills s ON s.skill_id = js.skill_id
        WHERE js.job_id = %s
        ORDER BY js.is_must DESC, COALESCE(s.category, ''), s.skill_name
        """,
        (job_id,),
    )
    return [
        {
            "skill_id": int(row["skill_id"]),
            "skill_name": row["skill_name"],
            "category": row.get("category"),
            "is_must": bool(row.get("is_must")),
            "importance": int(row.get("importance") or 3),
        }
        for row in cur.fetchall()
    ]


def _fetch_stored_requirement(cur: Any, job_id: int) -> dict[str, Any] | None:
    cur.execute(
        """
        SELECT
            professional_skill_score,
            project_experience_score,
            communication_score,
            learning_ability_score,
            pressure_resistance_score,
            source,
            confidence
        FROM job_ability_requirements
        WHERE job_id = %s
        LIMIT 1
        """,
        (job_id,),
    )
    return cur.fetchone()


def _ability_expectations_from_row(row: dict[str, Any]) -> dict[str, int]:
    return {
        ability: int(round(float(row[column] or 0)))
        for ability, column in ABILITY_SCORE_COLUMNS.items()
    }


def _upsert_job_ability_requirement(
    cur: Any,
    job_id: int,
    scores: dict[str, int],
    source: str,
    confidence: float,
) -> None:
    cur.execute(
        """
        INSERT INTO job_ability_requirements (
            job_id,
            professional_skill_score,
            project_experience_score,
            communication_score,
            learning_ability_score,
            pressure_resistance_score,
            source,
            confidence,
            created_at,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        ON CONFLICT (job_id)
        DO UPDATE SET
            professional_skill_score = EXCLUDED.professional_skill_score,
            project_experience_score = EXCLUDED.project_experience_score,
            communication_score = EXCLUDED.communication_score,
            learning_ability_score = EXCLUDED.learning_ability_score,
            pressure_resistance_score = EXCLUDED.pressure_resistance_score,
            source = EXCLUDED.source,
            confidence = EXCLUDED.confidence,
            updated_at = CURRENT_TIMESTAMP
        """,
        (
            job_id,
            scores["professional_skill"],
            scores["project_experience"],
            scores["communication"],
            scores["learning_ability"],
            scores["pressure_resistance"],
            source,
            confidence,
        ),
    )


def _has_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword in text for keyword in keywords)
