"""
协同召回：基于用户-岗位交互矩阵，利用 Jaccard 相似系数进行召回。

优化说明：
- 使用 Jaccard 相似系数替代简单的"有交集就算相似"
- 分数根据相似用户的相似度动态计算，不再固定打0.5
- 增加最低相似度阈值（可配置）
- 增加兜底逻辑：当 Jaccard 全为0时，降级为"同岗位分类下的热门岗位"
"""
from typing import List, Dict, Set, Tuple
from collections import Counter
from common import JOB_TYPE_KEYWORDS as category_keywords


def _jaccard_similarity(set_a: Set, set_b: Set) -> float:
    """计算 Jaccard 相似系数 = 交集大小 / 并集大小"""
    intersection = set_a & set_b
    union = set_a | set_b
    if not union:
        return 0.0
    return len(intersection) / len(union)


def _fallback_recall(user_id: str, user_item_matrix: Dict[str, List[str]],
                     jobs: List[Dict]) -> List[Dict]:
    """
    协同召回的兜底策略：
    当 Jaccard 找不到相似用户时，推荐当前用户已投递岗位的"同类岗位"。
    用岗位标题的关键词（如"后端"、"前端"）粗分类，推荐同类别中热门的。
    """
    current_user_jobs = set(user_item_matrix.get(user_id, []))
    if not current_user_jobs:
        return []

    # 判断用户投递过的岗位属于什么类别（使用 common.py 统一关键词）
    job_map = {job["id"]: job for job in jobs}
    user_categories = set()
    for jid in current_user_jobs:
        if jid in job_map:
            title = job_map[jid].get("title", "")
            for cat, keywords in category_keywords.items():
                if any(kw in title for kw in keywords):
                    user_categories.add(cat)

    if not user_categories:
        return []

    # 推荐同类别的其他热门岗位
    result = []
    for job in jobs:
        if job["id"] in current_user_jobs:
            continue
        title = job.get("title", "")
        is_same_category = False
        for cat in user_categories:
            if any(kw in title for kw in category_keywords[cat]):
                is_same_category = True
                break
        if is_same_category:
            # 用投递量作为热度分
            hot_score = job.get("apply_count", 0) / 200  # 简单归一化
            result.append({
                **job,
                "recall_score": round(min(hot_score, 1.0), 4),
                "recall_type": "collaborative_fallback",
            })

    result.sort(key=lambda x: x["recall_score"], reverse=True)
    return result


def collaborative_recall(
    user_id: str,
    user_item_matrix: Dict[str, List[str]],
    jobs: List[Dict],
    min_similarity: float = 0.1,
    top_similar_users: int = 20,
) -> List[Dict]:
    """
    基于 Jaccard 相似系数的协同召回。

    :param user_id: 当前用户 ID
    :param user_item_matrix: 用户-岗位交互矩阵 {user_id: [job_id, ...]}
    :param jobs: 岗位列表
    :param min_similarity: 最低相似度阈值
    :param top_similar_users: 最多取前N个相似用户
    :return: 召回结果列表
    """
    current_user_jobs = set(user_item_matrix.get(user_id, []))
    if not current_user_jobs:
        return []

    # 计算当前用户与其他每个用户的 Jaccard 相似度
    similarities: List[Tuple[str, float]] = []
    for uid, job_ids in user_item_matrix.items():
        if uid == user_id:
            continue
        sim = _jaccard_similarity(current_user_jobs, set(job_ids))
        if sim >= min_similarity:
            similarities.append((uid, sim))

    # 如果没有找到相似用户，触发兜底
    if not similarities:
        fallback = _fallback_recall(user_id, user_item_matrix, jobs)
        return fallback

    # 按相似度降序，取 top N
    similarities.sort(key=lambda x: x[1], reverse=True)
    similarities = similarities[:top_similar_users]

    # 收集相似用户的岗位，按相似度加权
    candidate_scores: Dict[str, float] = {}
    for uid, sim in similarities:
        for jid in user_item_matrix[uid]:
            if jid in current_user_jobs:
                continue
            candidate_scores[jid] = candidate_scores.get(jid, 0) + sim

    if not candidate_scores:
        return []

    # 归一化
    max_score = max(candidate_scores.values())
    if max_score > 0:
        for jid in candidate_scores:
            candidate_scores[jid] /= max_score

    # 映射回岗位信息
    job_map = {job["id"]: job for job in jobs}
    result = []
    for jid, score in candidate_scores.items():
        if jid in job_map:
            result.append({
                **job_map[jid],
                "recall_score": round(score, 4),
                "recall_type": "collaborative",
            })

    result.sort(key=lambda x: x["recall_score"], reverse=True)
    return result
