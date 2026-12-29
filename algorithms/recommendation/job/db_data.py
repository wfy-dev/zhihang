"""
PostgreSQL 数据提供器：从数据库读取岗位、用户画像、投递记录。
替换 mock_data.py，供 server.py 使用。

数据映射：
  jobs         → 岗位列表（含技能、公司、热度统计）
  applications → 用户-岗位交互矩阵
  resume_parsed→ 用户技能/学历
  job_seeker_profiles → 用户城市/薪资期望
  embedding    → 基于真实技能的 TF-IDF 向量
"""
from __future__ import annotations
import os
import json
import logging
from typing import List, Dict, Optional, Tuple
import numpy as np

logger = logging.getLogger("job_db_data")

_conn_pool = None  # 简易单连接缓存

# ────────── 数据库连接配置 ──────────
DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "127.0.0.1"),
    "port":     int(os.getenv("DB_PORT", "5432")),
    "dbname":   os.getenv("DB_NAME", "zhihang"),
    "user":     os.getenv("DB_USER", "zhihang"),
    "password": os.getenv("DB_PASSWORD", "123456"),
}


def _get_conn():
    """获取数据库连接（带缓存）"""
    global _conn_pool
    try:
        import psycopg2
    except ModuleNotFoundError:
        raise RuntimeError("请安装 psycopg2: pip install psycopg2-binary")

    if _conn_pool is not None and not _conn_pool.closed:
        try:
            _conn_pool.cursor().execute("SELECT 1")
            return _conn_pool
        except Exception:
            pass

    _conn_pool = psycopg2.connect(**DB_CONFIG)
    _conn_pool.autocommit = True
    return _conn_pool


# ══════════════════════════════════════════════════════
#  岗位数据
# ══════════════════════════════════════════════════════

def get_jobs_from_db(status: str = "published") -> List[Dict]:
    """
    从数据库读取所有已发布岗位及其技能、公司信息。
    返回格式兼容原有 pipeline（字段名与 mock_data 保持一致）。
    """
    conn = _get_conn()
    cur = conn.cursor()

    # 统计每个岗位的投递数（不依赖 user_behavior_logs 表）
    cur.execute("""
        SELECT j.job_id, j.title, c.name AS company, j.city,
               j.salary_min, j.salary_max, j.education_required,
               j.publish_time, c.company_id,
               COALESCE(app.apply_cnt, 0) AS apply_count
        FROM jobs j
        JOIN companies c ON c.company_id = j.company_id
        LEFT JOIN (
            SELECT job_id, COUNT(*) AS apply_cnt
            FROM applications GROUP BY job_id
        ) app ON app.job_id = j.job_id
        WHERE j.status = %s
        ORDER BY j.publish_time DESC
    """, (status,))
    rows = cur.fetchall()

    # 批量取出所有岗位的技能
    job_ids = [row[0] for row in rows]
    skills_map: Dict[int, List[str]] = {}
    if job_ids:
        cur.execute("""
            SELECT js.job_id, s.skill_name
            FROM job_skills js
            JOIN skills s ON s.skill_id = js.skill_id
            WHERE js.job_id = ANY(%s)
            ORDER BY js.job_id, js.is_must DESC
        """, (job_ids,))
        for jid, skill_name in cur.fetchall():
            skills_map.setdefault(jid, []).append(skill_name)

    jobs = []
    for row in rows:
        jid, title, company, city, s_min, s_max, edu, pub, cid, apps = row
        jobs.append({
            "id":              str(jid),
            "job_id_int":      jid,
            "title":           title,
            "company":         company,
            "company_id":      cid,
            "city":            city,
            "salary_min":      s_min,
            "salary_max":      s_max,
            "required_skills": skills_map.get(jid, []),
            "required_education": edu or "本科",
            "view_count":      0,       # user_behavior_logs 表暂未创建，默认为0
            "apply_count":     apps,
            "created_at":      pub,
        })

    logger.info(f"从数据库加载 {len(jobs)} 个岗位")
    return jobs


# ══════════════════════════════════════════════════════
#  用户-岗位交互矩阵
# ══════════════════════════════════════════════════════

def get_user_item_matrix_from_db(
    min_user_ids: Optional[List[int]] = None,
) -> Dict[str, List[str]]:
    """
    从 applications 表构建用户-岗位交互矩阵。
    { user_id (str): [job_id (str), ...] }
    """
    conn = _get_conn()
    cur = conn.cursor()

    if min_user_ids:
        cur.execute("""
            SELECT user_id, job_id FROM applications
            WHERE user_id = ANY(%s) AND status != 'withdrawn'
        """, (min_user_ids,))
    else:
        cur.execute("""
            SELECT user_id, job_id FROM applications
            WHERE status != 'withdrawn'
        """)

    matrix: Dict[str, List[str]] = {}
    for uid, jid in cur.fetchall():
        matrix.setdefault(str(uid), []).append(str(jid))

    logger.info(f"用户交互矩阵: {len(matrix)} 个用户")
    return matrix


# ══════════════════════════════════════════════════════
#  用户画像
# ══════════════════════════════════════════════════════

def get_user_profile_from_db(user_id: int) -> Dict:
    """
    从数据库读取用户画像：
    - skills:      from resume_parsed.skills (默认简历)
    - education:   from resume_parsed.education->>'highest'
    - city:        from job_seeker_profiles.desired_city
    - salary_expect: from job_seeker_profiles.salary_expectation_max
    """
    conn = _get_conn()
    cur = conn.cursor()

    # 求职者画像
    cur.execute(
        "SELECT desired_city, salary_expectation_max FROM job_seeker_profiles WHERE user_id = %s",
        (user_id,),
    )
    profile = cur.fetchone()
    city = profile[0] if profile else None
    salary_expect = profile[1] if profile else None

    # 默认简历中的技能和学历
    cur.execute("""
        SELECT rp.skills, rp.education
        FROM resume_parsed rp
        JOIN resumes r ON r.resume_id = rp.resume_id
        WHERE r.user_id = %s AND r.is_default = TRUE
        LIMIT 1
    """, (user_id,))
    row = cur.fetchone()
    if not row:
        # 无默认简历 → 取最新的
        cur.execute("""
            SELECT rp.skills, rp.education
            FROM resume_parsed rp
            JOIN resumes r ON r.resume_id = rp.resume_id
            WHERE r.user_id = %s
            ORDER BY r.updated_at DESC
            LIMIT 1
        """, (user_id,))
        row = cur.fetchone()

    skills = []
    education = "本科"
    if row:
        raw_skills = row[0]
        if isinstance(raw_skills, str):
            raw_skills = json.loads(raw_skills)
        skills = raw_skills if isinstance(raw_skills, list) else []

        raw_edu = row[1]
        if isinstance(raw_edu, str):
            raw_edu = json.loads(raw_edu)
        if isinstance(raw_edu, dict):
            education = raw_edu.get("highest", "本科")

    return {
        "user_id": str(user_id),
        "skills": skills,
        "education": education,
        "city": city,
        "salary_expect": salary_expect,
    }


# ══════════════════════════════════════════════════════
#  Embedding 向量（基于真实技能数据）
# ══════════════════════════════════════════════════════

def train_embeddings_from_db(
    jobs: Optional[List[Dict]] = None,
    user_skills: Optional[List[str]] = None,
) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """
    基于数据库岗位技能数据训练 TF-IDF 向量化器。
    Returns: (user_vector, {job_id: vector})
    """
    from embedding import build_vectorizer, skills_to_vector, build_job_vectors

    if jobs is None:
        jobs = get_jobs_from_db()
    if user_skills is None:
        user_skills = ["Python", "Java", "MySQL", "Linux"]

    # 收集所有技能文本
    all_texts = []
    for job in jobs:
        skills = job.get("required_skills", [])
        if skills:
            all_texts.append(" ".join(skills))
    if user_skills:
        all_texts.append(" ".join(user_skills))

    if not all_texts:
        return np.zeros(128, dtype=np.float32), {}

    vec = build_vectorizer(all_texts)
    job_vectors = build_job_vectors(jobs, vec)
    user_vector = skills_to_vector(user_skills, vec)
    return user_vector, job_vectors


# ══════════════════════════════════════════════════════
#  统一上下文加载（替代 _load_mock_context）
# ══════════════════════════════════════════════════════

def load_db_context(user_id: Optional[int] = None) -> Tuple[
    List[Dict], Dict[str, List[str]], np.ndarray, Dict[str, np.ndarray]
]:
    """
    一键加载数据库上下文：岗位 + 交互矩阵 + Embedding 向量。
    Returns: (jobs, user_item_matrix, user_vector, job_vectors)
    """
    jobs = get_jobs_from_db()
    matrix = get_user_item_matrix_from_db(
        [user_id] if user_id else None
    )

    user_skills = None
    if user_id:
        profile = get_user_profile_from_db(user_id)
        user_skills = profile["skills"]

    user_vec, job_vecs = train_embeddings_from_db(jobs, user_skills)
    return jobs, matrix, user_vec, job_vecs
