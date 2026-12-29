"""
MMR 多样性重排序模块

职责：
- 在精排后的 TOP 20 结果中引入多样性
- MMR 算法：λ·Relevance - (1-λ)·max(Similarity)
- 硬约束：同公司 ≤ 2 个、同岗位类型 ≤ 3 个
- 确保推荐列表公司/类型分布合理，避免集中
"""
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
import logging

from common import extract_job_type as _extract_job_type

logger = logging.getLogger("job_rerank")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
    logger.addHandler(handler)


def _compute_similarity(job_a: Dict, job_b: Dict) -> float:
    """
    计算两个岗位的相似度 (0-1)，用于 MMR 多样性惩罚。
    同公司 > 同类型 > 同城市
    """
    score = 0.0
    # 同公司 → 极高相似度
    if job_a.get("company") == job_b.get("company"):
        score = max(score, 1.0)
    # 同类型 → 高相似度
    if job_a.get("_job_type") == job_b.get("_job_type"):
        score = max(score, 0.6)
    # 同城市 → 低相似度（同城市不构成集中问题）
    if job_a.get("city") == job_b.get("city"):
        score = max(score, 0.15)
    return score


def mmr_rerank(
    jobs: List[Dict],
    top_n: int = 20,
    lambda_param: float = 0.65,
    max_per_company: int = 2,
    max_per_type: int = 3,
) -> List[Dict]:
    """
    MMR 多样性重排序。

    算法流程：
    1. 为每个岗位提取类型标签
    2. 归一化相关性分数（基于 fine_rank 产生的 rank_score）
    3. 迭代选取：每轮选 MMR 分数最高的岗位
       MMR = λ * relevance - (1-λ) * max(similarity to selected)
    4. 硬约束过滤：同公司 > max_per_company / 同类型 > max_per_type
    5. 未被选中的按原始分数补充（确保输出 top_n 个）

    :param jobs:       精排后的 TOP 20 候选列表（含 rank_score）
    :param top_n:      最终输出数量
    :param lambda_param:      相关性权重 (0-1)，越大越侧重相关度
    :param max_per_company:   同一公司最大岗位数
    :param max_per_type:      同一岗位类型最大数
    :return:           重排序后的岗位列表
    """
    if not jobs:
        return []

    # 1. 提取岗位类型
    for job in jobs:
        job["_job_type"] = _extract_job_type(job.get("title", ""))

    # 2. 归一化相关性分数
    scores = [j.get("rank_score", 0) for j in jobs]
    score_min, score_max = min(scores), max(scores)
    if score_max - score_min > 0:
        for job in jobs:
            job["_norm_rel"] = (job["rank_score"] - score_min) / (score_max - score_min)
    else:
        for job in jobs:
            job["_norm_rel"] = 0.5

    # 3. MMR 贪心选取
    remaining = list(range(len(jobs)))
    selected_indices: List[int] = []
    company_cnt = defaultdict(int)
    type_cnt = defaultdict(int)

    for _ in range(min(top_n, len(jobs))):
        best_mmr = -float("inf")
        best_idx = -1
        best_pos = -1

        for pos, idx in enumerate(remaining):
            job = jobs[idx]
            company = job.get("company", "")
            jtype = job["_job_type"]

            # 硬约束检查
            if company_cnt[company] >= max_per_company:
                continue
            if type_cnt[jtype] >= max_per_type:
                continue

            # MMR 计算
            relevance = job["_norm_rel"]
            if not selected_indices:
                mmr = relevance
            else:
                max_sim = max(_compute_similarity(job, jobs[s]) for s in selected_indices)
                mmr = lambda_param * relevance - (1 - lambda_param) * max_sim

            if mmr > best_mmr:
                best_mmr = mmr
                best_idx = idx
                best_pos = pos

        if best_idx < 0:
            break

        selected_indices.append(best_idx)
        remaining.pop(best_pos)
        company_cnt[jobs[best_idx].get("company", "")] += 1
        type_cnt[jobs[best_idx]["_job_type"]] += 1

    # 4. 补充不足的部分（MMR 硬约束触发后余下岗位，但补入时仍受约束）
    if len(selected_indices) < min(top_n, len(jobs)):
        for pos, idx in enumerate(remaining):
            if len(selected_indices) >= top_n:
                break
            job = jobs[idx]
            company = job.get("company", "")
            jtype = job["_job_type"]
            if company_cnt[company] >= max_per_company:
                continue
            if type_cnt[jtype] >= max_per_type:
                continue
            selected_indices.append(idx)
            company_cnt[company] += 1
            type_cnt[jtype] += 1

    # 4b. 仍不足时放宽约束：类型软限制最多 5 个，公司仍 ≤2
    if len(selected_indices) < min(top_n, len(jobs)):
        soft_type_max = max_per_type + 2  # 3 → 5
        for pos, idx in enumerate(remaining):
            if len(selected_indices) >= top_n:
                break
            job = jobs[idx]
            company = job.get("company", "")
            jtype = job["_job_type"]
            if company_cnt[company] >= max_per_company:
                continue
            if idx in selected_indices:
                continue
            if type_cnt[jtype] >= soft_type_max:
                continue
            selected_indices.append(idx)
            company_cnt[company] += 1
            type_cnt[jtype] += 1

    # 4c. 仍不足时最后兜底：仅限制公司，每种类型最多 6 个，确保输出 top_n 个
    if len(selected_indices) < min(top_n, len(jobs)):
        final_type_max = max_per_type + 3  # 3 → 6
        for pos, idx in enumerate(remaining):
            if len(selected_indices) >= top_n:
                break
            job = jobs[idx]
            company = job.get("company", "")
            jtype = job["_job_type"]
            if company_cnt[company] >= max_per_company:
                continue
            if idx in selected_indices:
                continue
            if type_cnt[jtype] >= final_type_max:
                continue
            selected_indices.append(idx)
            company_cnt[company] += 1
            type_cnt[jtype] += 1

    # 5. 组装结果（清理内部字段）
    result = []
    for rank, idx in enumerate(selected_indices, 1):
        job = dict(jobs[idx])
        job["rerank_order"] = rank
        job.pop("_norm_rel", None)  # 内部归一化字段，不对外输出
        result.append(job)

    # 6. 统计多样性指标
    companies = set(j.get("company") for j in result)
    types = set(j.get("_job_type") for j in result)
    logger.info(
        f"MMR 重排完成: {len(result)} 个岗位, "
        f"{len(companies)} 家公司, "
        f"{len(types)} 种类型, "
        f"λ={lambda_param}"
    )

    return result


def simple_dedup_rerank(
    jobs: List[Dict],
    top_n: int = 20,
    max_per_company: int = 2,
    max_per_type: int = 3,
) -> List[Dict]:
    """
    简单去重重排序（不依赖 MMR 排序分数，纯规则）。

    适用场景：
    - 没有精排分数时
    - 需要快速去重时

    逻辑：按原始顺序遍历，跳过超出限制的公司/类型。
    """
    if not jobs:
        return []

    for job in jobs:
        job["_job_type"] = _extract_job_type(job.get("title", ""))

    result = []
    company_cnt = defaultdict(int)
    type_cnt = defaultdict(int)

    for job in jobs:
        company = job.get("company", "")
        jtype = job["_job_type"]

        if company_cnt[company] >= max_per_company:
            continue
        if type_cnt[jtype] >= max_per_type:
            continue

        job["rerank_order"] = len(result) + 1
        result.append(dict(job))
        company_cnt[company] += 1
        type_cnt[jtype] += 1

        if len(result) >= top_n:
            break

    return result


def get_rerank_stats(jobs: List[Dict]) -> Dict:
    """
    获取重排后的分布统计。

    :return: {"companies": {...}, "types": {...}, "total": N}
    """
    company_dist = defaultdict(int)
    type_dist = defaultdict(int)
    for job in jobs:
        company_dist[job.get("company", "未知")] += 1
        _type = job.get("_job_type", _extract_job_type(job.get("title", "")))
        type_dist[_type] += 1
    return {
        "companies": dict(company_dist),
        "types": dict(type_dist),
        "total": len(jobs),
    }


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    from ranking.rule_rank import rule_rank
    from pipeline import recall_phase
    from mock_data import (
        get_mock_user_skills, get_mock_user_education, get_mock_user_city,
        get_mock_user_salary, get_mock_user_id,
        get_mock_jobs, get_mock_user_item_matrix,
    )
    from embedding import train_from_mock_data

    print("=" * 65)
    print("MMR 多样性重排序模块测试")
    print("=" * 65)

    user_skills = get_mock_user_skills()
    jobs = get_mock_jobs(count=500)
    user_vec, job_vecs = train_from_mock_data()
    candidates, stats = recall_phase(
        user_skills, get_mock_user_id(), get_mock_user_item_matrix(), jobs,
        user_vec, job_vecs,
        user_education=get_mock_user_education(),
        user_city=get_mock_user_city(),
        user_salary_expect=get_mock_user_salary(),
    )
    print(f"召回: {len(candidates)} 个候选")

    # 用规则排序模拟精排（无需模型）
    ranked = rule_rank(candidates, top_n=30)
    print(f"规则排序: TOP {len(ranked)}")

    print("\n--- 重排前 TOP 10（原始顺序） ---")
    for rank, job in enumerate(ranked[:10], 1):
        jtype = _extract_job_type(job["title"])
        print(f"  #{rank:<2} {job['title']:<20} | {job['company']:<10} | 类型:{jtype:<6} | 城市:{job.get('city','')}")

    # MMR 重排
    reranked = mmr_rerank(ranked, top_n=15, lambda_param=0.6)

    print("\n--- 重排后 TOP 15（MMR, λ=0.6） ---")
    for rank, job in enumerate(reranked, 1):
        jtype = job.get("_job_type", "?")
        print(f"  #{job.get('rerank_order', rank):<2} {job['title']:<20} | "
              f"{job['company']:<10} | 类型:{jtype:<6} | "
              f"分数:{job.get('rank_score', 0):.4f}")

    # 统计
    stats_info = get_rerank_stats(reranked)
    print(f"\n--- 分布统计 ---")
    print(f"公司分布: {stats_info['companies']}")
    print(f"类型分布: {stats_info['types']}")
    print(f"总计: {stats_info['total']}")
