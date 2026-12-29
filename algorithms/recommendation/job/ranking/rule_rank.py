"""
规则排序：基于召回阶段产出的特征，用加权公式对候选岗位进行精细排序。

功能：
- 输入：召回阶段的 ~500 个候选岗位
- 输出：排序后的 TOP 20 个岗位
- 特点：纯逻辑，不需要训练数据，立即可用

后续可替换为 LightGBM 模型（model/lgb_rank.py）
"""
from typing import List, Dict
from datetime import datetime, timezone


def rule_rank(candidates: List[Dict], top_n: int = 20) -> List[Dict]:
    """
    规则排序：综合召回分数和各维度匹配度，加权排序。

    排序逻辑：
    1. 计算每个岗位的基础得分（技能+学历+城市+薪资+热度）
    2. 同公司去重惩罚（同一家公司多个岗位时，后面的降权）
    3. 近期岗位奖励（7天内发布的岗位加分）
    """
    weights = {
        "w_recall": 0.35,   # 召回综合分（底座，排序建立在召回之上）
        "w_skill":  0.15,   # 技能微调（从 recall 的 detail 中拆出的技能单项）
        "w_edu":    0.10,   # 学历微调
        "w_city":   0.15,   # 城市微调
        "w_salary": 0.15,   # 薪资微调
        "w_hot":    0.10,   # 热度补充（冷启动友好）
    }

    # 收集原始热度值，用于动态归一化
    raw_hot_scores = []
    for job in candidates:
        raw_hot_scores.append(
            job.get("view_count", 0) * 0.3 + job.get("apply_count", 0) * 0.7
        )
    hot_min = min(raw_hot_scores) if raw_hot_scores else 0
    hot_max = max(raw_hot_scores) if raw_hot_scores else 1
    hot_range = hot_max - hot_min

    now = datetime.now(timezone.utc)

    scored = []
    for job in candidates:
        detail = job.get("detail", {})

        # === 基础分 ===
        recall_score = job.get("recall_score", 0)
        skill_score = detail.get("skill_score", recall_score)
        edu_score = detail.get("edu_score", 1.0)
        city_score = detail.get("city_score", 1.0)
        salary_score = detail.get("salary_score", 1.0)

        # 热度分动态归一化
        hot_raw = job.get("view_count", 0) * 0.3 + job.get("apply_count", 0) * 0.7
        hot_score = (hot_raw - hot_min) / hot_range if hot_range > 0 else 0.5

        rank_score = (
            recall_score * weights["w_recall"]
            + skill_score * weights["w_skill"]
            + edu_score * weights["w_edu"]
            + city_score * weights["w_city"]
            + salary_score * weights["w_salary"]
            + hot_score * weights["w_hot"]
        )

        scored.append({
            **job,
            "rank_score": rank_score,
            "company": job.get("company", ""),
            "created_at": job.get("created_at"),
            "rank_detail": {
                "recall_score": round(recall_score, 4),
                "skill_score": round(skill_score, 4),
                "edu_score": round(edu_score, 4),
                "city_score": round(city_score, 4),
                "salary_score": round(salary_score, 4),
                "hot_score": round(hot_score, 4),
            },
        })

    # === 按 rank_score 降序初步排序 ===
    scored.sort(key=lambda x: x["rank_score"], reverse=True)

    # === 重排：同公司去重惩罚 + 发布时间奖励 ===
    company_count: Dict[str, int] = {}
    final_ranked = []
    for job in scored:
        company = job.get("company", "")
        penalty = 1.0

        # 同公司第2次出现 → 降权10%，第3次出现→降权20%
        if company:
            count = company_count.get(company, 0)
            if count > 0:
                penalty -= 0.1 * count
            company_count[company] = count + 1

        # 发布时间奖励：7天内+0.05，30天内+0.02
        created_at = job.get("created_at")
        recency_bonus = 0.0
        if created_at:
            try:
                days_ago = (now - created_at).days
                if days_ago <= 7:
                    recency_bonus = 0.05
                elif days_ago <= 30:
                    recency_bonus = 0.02
            except Exception:
                pass

        job["rank_score"] = round(job["rank_score"] * penalty + recency_bonus, 4)
        job["rank_detail"]["company_penalty"] = round(1 - penalty, 4)
        job["rank_detail"]["recency_bonus"] = round(recency_bonus, 4)
        final_ranked.append(job)

    # 重排后重新排序
    final_ranked.sort(key=lambda x: x["rank_score"], reverse=True)
    return final_ranked[:top_n]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "..")
    from pipeline import recall_phase
    from mock_data import (
        get_mock_user_skills, get_mock_user_education, get_mock_user_city,
        get_mock_user_salary, get_mock_user_id,
        get_mock_jobs, get_mock_user_item_matrix, get_mock_vectors,
    )

    print("=" * 60)
    print("排序模块本地测试（规则排序）")
    print("=" * 60)

    user_skills = get_mock_user_skills()
    user_edu = get_mock_user_education()
    user_city = get_mock_user_city()
    user_salary = get_mock_user_salary()
    user_id = get_mock_user_id()
    jobs = get_mock_jobs(count=500)
    matrix = get_mock_user_item_matrix()
    from embedding import train_from_mock_data
    user_vec, job_vecs = train_from_mock_data()

    candidates, stats = recall_phase(
        user_skills, user_id, matrix, jobs,
        user_vec, job_vecs,
        user_education=user_edu,
        user_city=user_city,
        user_salary_expect=user_salary,
    )

    print(f"\n召回阶段产出: {len(candidates)} 个候选")

    top10 = rule_rank(candidates, top_n=10)

    print(f"\n规则排序后 TOP 10:")
    print("-" * 95)
    print(f"{'排名':<4} {'岗位ID':<10} {'标题':<18} {'总分':<8} {'城市':<6} {'公司':<8} {'时间奖励':<8}")
    print("-" * 95)
    for rank, job in enumerate(top10, 1):
        rb = job["rank_detail"].get("recency_bonus", 0)
        print(f"{rank:<4} {job['id']:<10} {job['title']:<18} "
              f"{job['rank_score']:<8} {job.get('city', '-'):<6} "
              f"{job.get('company', '-'):<8} {rb:<8}")
