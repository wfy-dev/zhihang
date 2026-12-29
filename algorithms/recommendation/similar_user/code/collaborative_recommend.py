# algorithms/recommendation/similar-user/collaborative_recommend.py
# 协同推荐聚合（统计相似用户群的投递与收藏行为）
# 负责人：fky
# 创建时间:2026-5-24
from collections import Counter


def aggregate_recommendations(similar_users, behaviors, target_user_id,
                              mock_jobs=None, mock_experiences=None):
    """
    聚合相似用户群的行为，生成协同推荐结果
    输入：
        similar_users：Top-K 相似用户列表（来自 user_similarity.py）
        behaviors：全量行为日志列表
        target_user_id：目标用户 ID（用于剔除已交互内容）
        mock_jobs：岗位数据字典（可选，用于展示岗位名称）
        mock_experiences：面经数据字典（可选，用于展示面经标题）
    输出：
        {"jobs": [...], "experiences": [...]}
    解释：
        每个用户所属的相似用户群是similar_users返回的相似用户列表,
        本代码通过目标的相似用户群来为目标提供协同推荐,推荐工作和面经列表。
    """
    # 获取用户群的用户 ID 集合
    similar_ids = {u["user_id"] for u in similar_users}

    # 获取目标用户已交互的内容
    target_interacted_jobs = set()
    target_interacted_exps = set()
    for b in behaviors:
        if b["user_id"] == target_user_id:
            if b["target_type"] == "job":
                target_interacted_jobs.add(b["target_id"])
            elif b["target_type"] == "exp":
                target_interacted_exps.add(b["target_id"])

    # 统计用户群中用户的行为
    job_counter = Counter()
    exp_counter = Counter()

    for b in behaviors:
        if b["user_id"] not in similar_ids:
            continue
        if b["target_type"] == "job":
            job_counter[b["target_id"]] += 1
        elif b["target_type"] == "exp":
            exp_counter[b["target_id"]] += 1

    # 剔除目标用户已交互的内容，按热度降序排列
    recommended_jobs = []
    for job_id, count in job_counter.most_common():
        if job_id not in target_interacted_jobs:
            item = {"job_id": job_id, "heat": count}
            if mock_jobs and job_id in mock_jobs:
                item["title"] = mock_jobs[job_id]["title"]
                item["company"] = mock_jobs[job_id]["company"]
            recommended_jobs.append(item)

    recommended_exps = []
    for exp_id, count in exp_counter.most_common():
        if exp_id not in target_interacted_exps:
            item = {"exp_id": exp_id, "heat": count}
            if mock_experiences and exp_id in mock_experiences:
                item["title"] = mock_experiences[exp_id]["title"]
                item["company"] = mock_experiences[exp_id]["company"]
            recommended_exps.append(item)

    return {
        "jobs": recommended_jobs,
        "experiences": recommended_exps
    }