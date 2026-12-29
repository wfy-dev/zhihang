"""
FastAPI 服务：岗位推荐引擎（召回 → 粗排 → 精排 → 重排 → 解释）。
启动方式：uvicorn server:app --reload --port 5000

数据源：PostgreSQL（db_data.py）
环境变量：DB_HOST / DB_PORT / DB_NAME / DB_USER / DB_PASSWORD

接口：
  GET  /health      — 健康检查
  POST /recommend   — 首页推荐（全链路 TOP 20）
  POST /match       — 单岗位匹配度分析（岗位详情页 / 投递前能力评估）
  POST /similar     — 相似岗位推荐（看了又看）
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
import uvicorn
import logging

from pipeline import recall_phase, coarse_rank_phase, fine_rank_phase, re_rank_phase, explain_phase
from ranking.match_explain import calculate_match
from recall.vector_recall import vector_recall

logger = logging.getLogger("job_server")
logger.setLevel(logging.INFO)
if not logger.handlers:
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
    logger.addHandler(h)

app = FastAPI(title="岗位推荐引擎", version="5.0.0")


# ──────────────────── 请求模型 ────────────────────

class RecommendRequest(BaseModel):
    """首页推荐请求"""
    user_id: str                          # DB user_id，如 "6"
    user_skills: List[str]
    user_education: Optional[str] = None
    user_city: Optional[str] = None
    user_salary_expect: Optional[int] = None
    recall_config: Optional[Dict] = None  # 可选：自定义召回参数


class MatchRequest(BaseModel):
    """单岗位匹配分析请求"""
    job_id: str                           # DB job_id，如 "1"
    user_skills: List[str]
    user_education: Optional[str] = None
    user_city: Optional[str] = None
    user_salary_expect: Optional[int] = None


class SimilarRequest(BaseModel):
    """相似岗位推荐请求"""
    job_id: str
    top_n: int = 10
    exclude_job_id: Optional[str] = None


# ──────────────────── 辅助函数 ────────────────────

def _load_db_context(user_id: Optional[str] = None):
    """从数据库加载岗位、交互矩阵、Embedding 向量"""
    try:
        from db_data import load_db_context
        uid = int(user_id) if user_id else None
        return load_db_context(user_id=uid)
    except Exception as e:
        logger.warning(f"数据库加载失败，回退 Mock: {e}")
        from mock_data import get_mock_jobs, get_mock_user_item_matrix
        from embedding import train_from_mock_data
        return (
            get_mock_jobs(count=500),
            get_mock_user_item_matrix(),
            *train_from_mock_data(),
        )


# ──────────────────── 接口 ────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "module": "job-recommend", "source": "postgresql"}


@app.post("/recommend")
def recommend(req: RecommendRequest):
    """首页推荐：全链路（召回→粗排→精排→重排→解释）→ TOP 20"""
    jobs, matrix, user_vec, job_vecs = _load_db_context(req.user_id)

    try:
        candidates, stats = recall_phase(
            user_skills=req.user_skills, user_id=req.user_id,
            user_item_matrix=matrix, jobs=jobs,
            user_vector=user_vec, job_vectors=job_vecs,
            user_education=req.user_education, user_city=req.user_city,
            user_salary_expect=req.user_salary_expect,
            recall_config=req.recall_config,
        )

        coarse = coarse_rank_phase(candidates, top_n=200)
        fine = fine_rank_phase(coarse, top_n=20)
        reranked = re_rank_phase(fine, req.user_skills, req.user_education, req.user_city)
        explained = explain_phase(reranked, req.user_skills, req.user_education,
                                  req.user_city, req.user_salary_expect)

        return {
            "candidates": explained,
            "stats": stats,
            "recall_count": len(candidates),
            "coarse_count": len(coarse),
            "fine_count": len(fine),
            "rerank_count": len(reranked),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/match")
def match_job(req: MatchRequest):
    """单岗位匹配分析：只跑匹配解释，不跑全链路"""
    jobs, _, _, _ = _load_db_context()

    target_job = next((j for j in jobs if j["id"] == req.job_id), None)
    if target_job is None:
        raise HTTPException(status_code=404, detail=f"岗位不存在: {req.job_id}")

    try:
        detail = calculate_match(
            target_job, req.user_skills,
            req.user_education, req.user_city, req.user_salary_expect,
        )
        return {
            "job_id": req.job_id,
            "job_title": target_job.get("title", ""),
            "company": target_job.get("company", ""),
            "city": target_job.get("city", ""),
            "salary_min": target_job.get("salary_min"),
            "salary_max": target_job.get("salary_max"),
            "required_skills": target_job.get("required_skills", []),
            "required_education": target_job.get("required_education", ""),
            "match_score": int(detail.overall),
            "match_skill_score": detail.skill_score,
            "match_edu_score": detail.edu_score,
            "match_city_score": detail.city_score,
            "match_salary_score": detail.salary_score,
            "match_summary": detail.summary,
            "match_skills": detail.matched_skills,
            "match_missing": detail.missing_skills,
            "match_extra": detail.extra_skills,
            "match_highlights": detail.highlights,
            "match_gaps": detail.gaps,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/similar")
def similar_jobs(req: SimilarRequest):
    """相似岗位推荐：向量召回，看了又看"""
    jobs, _, _, job_vecs = _load_db_context()

    ref_job = next((j for j in jobs if j["id"] == req.job_id), None)
    if ref_job is None:
        raise HTTPException(status_code=404, detail=f"岗位不存在: {req.job_id}")

    ref_vector = job_vecs.get(req.job_id)
    if ref_vector is None:
        raise HTTPException(status_code=404, detail=f"岗位向量不存在: {req.job_id}")

    try:
        similar = vector_recall(ref_vector, job_vecs, jobs, top_n=req.top_n)
        exclude_id = req.exclude_job_id or req.job_id
        filtered = [j for j in similar if j["id"] != exclude_id]

        return {
            "reference_job": {
                "id": req.job_id,
                "title": ref_job.get("title", ""),
                "company": ref_job.get("company", ""),
            },
            "similar_jobs": [
                {
                    "id": j["id"],
                    "title": j.get("title", ""),
                    "company": j.get("company", ""),
                    "city": j.get("city", ""),
                    "salary_min": j.get("salary_min"),
                    "salary_max": j.get("salary_max"),
                    "required_skills": j.get("required_skills", []),
                    "similarity": j["recall_score"],
                }
                for j in filtered[:req.top_n]
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)
