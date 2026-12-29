"""
合成训练数据生成器：为 LightGBM 模型生成模拟的训练数据。

逻辑：
- 从召回阶段拿到候选岗位及其特征
- 根据规则生成"伪用户行为标签"
- 模拟真实世界中用户对推荐结果的行为反馈

等真实数据到位后，只需替换本文件的输入源即可。
"""
from typing import List, Dict, Tuple
import random
import numpy as np
from common import extract_ranking_features


def generate_training_data(
    candidates: List[Dict],
    user_city: str = None,
    sample_size: int = 5000,
    random_seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    从召回候选生成合成训练数据。

    每条样本包括特征向量和标签：
    - label=2: 投递（高度匹配）
    - label=1: 点击查看（中等匹配）
    - label=0: 忽略（不匹配）

    :param candidates: 召回阶段候选岗位列表
    :param user_city: 用户所在城市（用于地域匹配判断）
    :param sample_size: 生成的样本数
    :param random_seed: 随机种子（保证可复现）
    :return: (特征矩阵, 标签数组)
    """
    random.seed(random_seed)
    np.random.seed(random_seed)

    if not candidates:
        return np.array([]), np.array([])

    features = []
    labels = []

    for _ in range(sample_size):
        # 随机选一个候选岗位
        job = random.choice(candidates)
        detail = job.get("detail", {})

        # === 构造特征向量（7维） ===
        skill_score = detail.get("skill_score", 0.5)
        edu_score = detail.get("edu_score", 1.0)
        city_score = detail.get("city_score", 1.0)
        salary_score = detail.get("salary_score", 1.0)
        recall_score = job.get("recall_score", 0.5)

        # 热度特征
        view_count = job.get("view_count", 0)
        apply_count = job.get("apply_count", 0)
        hot_score = min(1.0, (view_count * 0.3 + apply_count * 0.7) / 2000)

        feature_vec = [
            skill_score,
            edu_score,
            city_score,
            salary_score,
            recall_score,
            hot_score,
            float(job.get("created_at") is not None),  # 是否有发布时间
        ]
        features.append(feature_vec)

        # === 根据规则生成标签 ===
        # 高分技能 + 同城 → 大概率投递
        if skill_score > 0.8 and city_score == 1.0:
            label = 2 if random.random() < 0.7 else 1
        # 中等匹配 → 可能点击
        elif skill_score > 0.5:
            label = 1 if random.random() < 0.5 else 0
        # 低匹配 → 大概率忽略
        else:
            label = 1 if random.random() < 0.15 else 0

        labels.append(label)

    return np.array(features), np.array(labels)


def print_data_summary(features: np.ndarray, labels: np.ndarray):
    """打印训练数据统计信息"""
    if len(features) == 0:
        print("训练数据为空")
        return

    print(f"样本总数: {len(features)}")
    print(f"特征维度: {features.shape[1]}")

    unique, counts = np.unique(labels, return_counts=True)
    print(f"标签分布:")
    for label, count in zip(unique, counts):
        name = {0: "忽略", 1: "点击", 2: "投递"}.get(int(label), "未知")
        print(f"  {name}({int(label)}): {count} ({count/len(labels)*100:.1f}%)")

    print(f"\n特征取值范围:")
    for i in range(features.shape[1]):
        col = features[:, i]
        print(f"  特征{i}: [{col.min():.3f}, {col.max():.3f}] 均值={col.mean():.3f}")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "..")
    from pipeline import recall_phase
    from mock_data import (
        get_mock_user_skills, get_mock_user_education, get_mock_user_city,
        get_mock_user_salary, get_mock_user_id,
        get_mock_jobs, get_mock_user_item_matrix, get_mock_vectors,
    )

    # 先跑召回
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

    print("=" * 50)
    print("合成训练数据生成")
    print("=" * 50)

    features, labels = generate_training_data(
        candidates,
        user_city=user_city,
        sample_size=50000,
    )

    print_data_summary(features, labels)
