"""
岗位推荐 Pipeline（完整链路：召回 → 粗排 → 精排 → 重排 → 解释）

职责：
- 多路召回：4路召回融合，输出 ~300 候选
- 粗排：LightGBM 快速筛选至 ~200 个
- 精排：DeepFM 精细排序，输出 TOP 20
- 重排：MMR 多样性打散，公司/类型去重
- 解释：匹配度计算 + 自然语言推荐理由
"""
from typing import List, Dict, Optional, Tuple
import logging
import numpy as np

from recall.content_recall import content_recall
from recall.collaborative_recall import collaborative_recall
from recall.hot_recall import hot_recall
from recall.vector_recall import vector_recall
from ranking.rule_rank import rule_rank
from ranking.lgb_rank import lgb_rank as coarse_rank
from ranking.deepfm_rank import deepfm_rank as fine_rank
from ranking.re_rank import mmr_rerank, get_rerank_stats
from ranking.match_explain import explain_batch

logger = logging.getLogger("job_recall")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
    logger.addHandler(handler)


def recall_phase(
    user_skills: List[str],
    user_id: str,
    user_item_matrix: Dict[str, List[str]],
    jobs: List[Dict],
    user_vector: np.ndarray,
    job_vectors: Dict[str, np.ndarray],
    user_education: Optional[str] = None,
    user_city: Optional[str] = None,
    user_salary_expect: Optional[int] = None,
    recall_config: Optional[Dict] = None,
) -> Tuple[List[Dict], Dict[str, int]]:
    """多路召回融合入口"""
    if recall_config is None:
        recall_config = {
            "content_top_n": 200, "hot_top_n": 100, "vector_top_n": 200,
            "content_edu_weight": 0.15, "content_city_weight": 0.10, "content_salary_weight": 0.10,
            "collab_min_similarity": 0.1, "collab_top_users": 20,
            "hot_view_weight": 0.3, "hot_apply_weight": 0.7,
        }
    if not jobs:
        return [], {}

    stats = {}
    candidates = {}
    try:
        cr = content_recall(user_skills, jobs, user_education=user_education, user_city=user_city,
                            user_salary_expect=user_salary_expect,
                            edu_weight=recall_config["content_edu_weight"],
                            city_weight=recall_config["content_city_weight"],
                            salary_weight=recall_config["content_salary_weight"])
        added = 0
        for item in cr[:recall_config["content_top_n"]]:
            if item["id"] not in candidates:
                candidates[item["id"]] = item; added += 1
        stats["content"] = added
        logger.info(f"内容召回: {len(cr)} 个候选, 新加入 {added} 个")
    except Exception as e:
        logger.error(f"内容召回异常: {e}"); stats["content"] = 0

    try:
        collab = collaborative_recall(user_id, user_item_matrix, jobs,
                                      min_similarity=recall_config["collab_min_similarity"],
                                      top_similar_users=recall_config["collab_top_users"])
        added = 0
        for item in collab:
            if item["id"] not in candidates:
                candidates[item["id"]] = item; added += 1
        stats["collaborative"] = added
        logger.info(f"协同召回: {len(collab)} 个候选, 新加入 {added} 个")
    except Exception as e:
        logger.error(f"协同召回异常: {e}"); stats["collaborative"] = 0

    try:
        hot = hot_recall(jobs, top_n=recall_config["hot_top_n"],
                         view_weight=recall_config["hot_view_weight"],
                         apply_weight=recall_config["hot_apply_weight"])
        added = 0
        for item in hot:
            if item["id"] not in candidates:
                candidates[item["id"]] = item; added += 1
        stats["hot"] = added
        logger.info(f"热度召回: {len(hot)} 个候选, 新加入 {added} 个")
    except Exception as e:
        logger.error(f"热度召回异常: {e}"); stats["hot"] = 0

    try:
        vec = vector_recall(user_vector, job_vectors, jobs, top_n=recall_config["vector_top_n"])
        added = 0
        for item in vec:
            if item["id"] not in candidates:
                candidates[item["id"]] = item; added += 1
        stats["vector"] = added
        logger.info(f"向量召回: {len(vec)} 个候选, 新加入 {added} 个")
    except Exception as e:
        logger.error(f"向量召回异常: {e}"); stats["vector"] = 0

    result = list(candidates.values())
    result.sort(key=lambda x: x.get("recall_score", 0), reverse=True)
    logger.info(f"召回融合完成: 总计 {len(result)} 个候选")
    return result, stats


def coarse_rank_phase(
    candidates: List[Dict],
    top_n: int = 200,
) -> List[Dict]:
    """
    粗排阶段：LightGBM 快速筛选。

    :param candidates: 召回 phase 的 ~300 个候选
    :param top_n: 保留 ~200 个
    :return: 粗排后列表
    """
    if not candidates:
        return []
    logger.info(f"粗排: {len(candidates)} 个候选 → 输出 {top_n} 个")
    return coarse_rank(candidates, top_n=top_n)


def fine_rank_phase(
    candidates: List[Dict],
    top_n: int = 20,
) -> List[Dict]:
    """
    精排阶段：DeepFM 精细排序。

    :param candidates: 粗排后的 ~200 个候选
    :param top_n: TOP N
    :return: 精排后的 TOP N
    """
    if not candidates:
        return []
    logger.info(f"精排: {len(candidates)} 个候选 → 输出 {top_n} 个")
    return fine_rank(candidates, top_n=top_n)


def re_rank_phase(
    candidates: List[Dict],
    user_skills: List[str],
    user_education: Optional[str] = None,
    user_city: Optional[str] = None,
    top_n: int = 20,
    lambda_param: float = 0.65,
    max_per_company: int = 2,
    max_per_type: int = 3,
) -> List[Dict]:
    """
    重排阶段：MMR 多样性打散。

    :param candidates:      精排后的 TOP 20
    :param user_skills:     用户技能（用于类型识别上下文）
    :param user_education:  用户学历
    :param user_city:       用户期望城市
    :param top_n:           输出数量
    :param lambda_param:    MMR 相关性权重
    :param max_per_company: 同公司最大岗位数
    :param max_per_type:    同类型最大岗位数
    :return:                重排后的岗位列表
    """
    if not candidates:
        return []
    logger.info(f"重排: {len(candidates)} 个候选 → 输出 {top_n} 个 (λ={lambda_param})")
    result = mmr_rerank(candidates, top_n=top_n, lambda_param=lambda_param,
                        max_per_company=max_per_company, max_per_type=max_per_type)
    stats = get_rerank_stats(result)
    logger.info(f"重排完成: {result[0].get('rerank_order', '?')} 排名, "
                f"公司分布={stats['companies']}, 类型分布={stats['types']}")
    return result


def explain_phase(
    candidates: List[Dict],
    user_skills: List[str],
    user_education: Optional[str] = None,
    user_city: Optional[str] = None,
    user_salary_expect: Optional[int] = None,
) -> List[Dict]:
    """
    匹配解释阶段：计算匹配度并生成推荐理由。

    :param candidates:        重排后的岗位列表
    :param user_skills:       用户技能
    :param user_education:    用户学历
    :param user_city:         用户期望城市
    :param user_salary_expect: 用户期望薪资(K)
    :return:                  附加了 match_* 字段的岗位列表
    """
    if not candidates:
        return []
    logger.info(f"匹配解释: 为 {len(candidates)} 个岗位生成匹配度分析")
    result = explain_batch(candidates, user_skills, user_education, user_city, user_salary_expect)
    # 清理内部字段，防止泄露到 API 响应
    for j in result:
        j.pop("_job_type", None)
        j.pop("_norm_rel", None)
    return result


if __name__ == "__main__":
    from mock_data import (
        get_mock_user_skills, get_mock_user_education, get_mock_user_city,
        get_mock_user_salary, get_mock_user_id,
        get_mock_jobs, get_mock_user_item_matrix, get_mock_vectors,
    )
    from embedding import train_from_mock_data

    user_skills = get_mock_user_skills()
    user_edu = get_mock_user_education()
    user_city = get_mock_user_city()
    user_salary = get_mock_user_salary()
    jobs = get_mock_jobs(count=500)
    user_vec, job_vecs = train_from_mock_data()

    print("=" * 70)
    print("岗位推荐 Pipeline 完整测试（召回→粗排→精排→重排→解释）")
    print("=" * 70)

    # 1. 召回
    candidates, stats = recall_phase(
        user_skills, get_mock_user_id(), get_mock_user_item_matrix(), jobs,
        user_vec, job_vecs,
        user_education=user_edu,
        user_city=user_city,
        user_salary_expect=user_salary,
    )
    print(f"\n[1.召回] → {len(candidates)} 个候选 ({stats})")

    # 2. 粗排
    coarse = coarse_rank_phase(candidates, top_n=200)
    print(f"[2.粗排] → {len(coarse)} 个候选")

    # 3. 精排
    fine = fine_rank_phase(coarse, top_n=20)
    print(f"[3.精排] → {len(fine)} 个最终推荐")

    print("\n--- 精排 TOP 10 ---")
    for rank, job in enumerate(fine[:10], 1):
        print(f"  #{rank:<2} {job['title']:<18} | {job['company']:<10} | "
              f"精排分={job.get('rank_score', 0):.4f}")

    # 4. 重排 (MMR 多样性)
    reranked = re_rank_phase(fine, user_skills, user_edu, user_city)
    stats_info = get_rerank_stats(reranked)
    print(f"\n[4.重排] → {len(reranked)} 个岗位")
    print(f"  公司分布: {stats_info['companies']}")
    print(f"  类型分布: {stats_info['types']}")

    print("\n--- 重排后 TOP 20 (MMR 多样性) ---")
    for job in reranked:
        print(f"  #{job.get('rerank_order', '?'):<2} {job['title']:<18} | "
              f"{job['company']:<10} | 类型:{job.get('_job_type', '?'):<6} | "
              f"精排分={job.get('rank_score', 0):.4f}")

    # 5. 解释
    explained = explain_phase(reranked, user_skills, user_edu, user_city, user_salary)
    print(f"\n[5.解释] → {len(explained)} 个岗位已生成匹配分析")

    print(f"\n{'='*105}")
    print(f"{'排名':<4} {'岗位':<18} {'精排分':<8} {'技能':<4} {'学历':<4} {'城市':<4} {'薪资':<4} {'评语'}")
    print(f"{'='*105}")
    for job in explained:
        print(f"  #{job.get('rerank_order', '?'):<2} {job['title']:<18} "
              f"{job.get('rank_score', 0):<8.4f} "
              f"{job['match_skill_score']:<4.0f} {job['match_edu_score']:<4.0f} "
              f"{job['match_city_score']:<4.0f} {job['match_salary_score']:<4.0f} "
              f"{job['match_summary']}")
