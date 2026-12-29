"""
热度召回：推荐平台上近期热门岗位，解决冷启动问题。

优化说明：
- view_weight / apply_weight / time_decay_rate 全部可配置
- 增加了时间衰减因子的可解释性注释
- 新增空数据保护
"""
from typing import List, Dict, Optional
from datetime import datetime, timezone


def hot_recall(
    jobs: List[Dict],
    top_n: int = 100,
    view_weight: float = 0.3,
    apply_weight: float = 0.7,
    time_decay_rate: float = 0.1,
    min_hot_score: float = 0.0,
) -> List[Dict]:
    """
    基于岗位热度进行召回。

    热度公式：
        hot_score = (view_count * view_weight + apply_count * apply_weight)
                    * time_decay_factor

    时间衰减因子 = max(0.1, 1 / (1 + 已发布天数 * time_decay_rate))
    其中 time_decay_rate 越大，衰减越快（越看重近期岗位）

    :param jobs: 岗位列表，每项含 view_count, apply_count, created_at
    :param top_n: 返回的岗位数量上限
    :param view_weight: 浏览量权重
    :param apply_weight: 投递量权重
    :param time_decay_rate: 时间衰减速率
    :param min_hot_score: 最低热度分过滤
    :return: 召回结果列表
    """
    if not jobs:
        return []

    now = datetime.now(timezone.utc)
    scored_jobs = []

    # 第一步：收集所有原始热度值，用于后续归一化
    raw_scores = []

    for job in jobs:
        view_count = job.get("view_count", 0)
        apply_count = job.get("apply_count", 0)

        # 时间衰减
        created_at = job.get("created_at")
        if created_at:
            days_since_created = (now - created_at).days
            time_decay = max(0.1, 1.0 / (1 + days_since_created * time_decay_rate))
        else:
            time_decay = 1.0

        # 原始热度得分
        raw_score = (view_count * view_weight + apply_count * apply_weight) * time_decay

        if raw_score < min_hot_score:
            continue

        raw_scores.append(raw_score)
        scored_jobs.append({
            **job,
            "recall_score_raw": raw_score,
            "recall_type": "hot",
            "detail": {
                "view_count": view_count,
                "apply_count": apply_count,
                "time_decay": round(time_decay, 4),
            },
        })

    if not scored_jobs:
        return []

    # 第二步：Min-Max 归一化，让热度分落在 0~1 区间
    # 避免浏览量巨大的岗位分数压倒其他召回路的结果
    min_raw = min(raw_scores)
    max_raw = max(raw_scores)
    score_range = max_raw - min_raw

    for idx, job in enumerate(scored_jobs):
        if score_range > 0:
            normalized = (raw_scores[idx] - min_raw) / score_range
        else:
            normalized = 0.5  # 所有分数相同的情况
        job["recall_score"] = round(normalized, 4)
        job["detail"]["normalized"] = round(normalized, 4)

    scored_jobs.sort(key=lambda x: x["recall_score"], reverse=True)
    return scored_jobs[:top_n]
