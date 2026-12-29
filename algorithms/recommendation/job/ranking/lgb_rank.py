"""
LightGBM 粗排模型：用 LightGBM 对召回候选进行粗筛。

职责：
- 输入：召回阶段 ~300 个候选
- 输出：粗排后 ~200 个候选（供精排使用）
- 模型不存在时自动回退到规则排序
"""
from typing import List, Dict, Optional
import os
import numpy as np
import logging

from ranking.rule_rank import rule_rank

logger = logging.getLogger("job_ranking")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
    logger.addHandler(handler)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
MODEL_PATH = os.path.join(MODEL_DIR, "lgb_rank_model.txt")


def _extract_features(candidates: List[Dict]) -> np.ndarray:
    """从候选岗位中提取特征矩阵（统一入口）"""
    from common import extract_ranking_features
    return extract_ranking_features(candidates)


def train_model(features: np.ndarray, labels: np.ndarray) -> object:
    """训练 LightGBM 粗排模型"""
    import lightgbm as lgb

    group = [len(features)]
    train_data = lgb.Dataset(features, label=labels, group=group)
    params = {
        "objective": "multiclass",
        "num_class": 3,
        "metric": "multi_logloss",
        "boosting_type": "gbdt",
        "num_leaves": 31,
        "learning_rate": 0.05,
        "feature_fraction": 0.8,
        "bagging_fraction": 0.8,
        "bagging_freq": 5,
        "verbose": -1,
        "num_threads": 4,
    }
    logger.info("开始训练 LightGBM 粗排模型...")
    model = lgb.train(params, train_data, num_boost_round=200)
    logger.info("粗排模型训练完成")
    return model


def save_model(model, path: str = MODEL_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    model.save_model(path)
    logger.info(f"粗排模型已保存到 {path}")


def load_model(path: str = MODEL_PATH) -> Optional[object]:
    if not os.path.exists(path):
        logger.warning(f"粗排模型文件不存在: {path}")
        return None
    try:
        import lightgbm as lgb
    except ModuleNotFoundError:
        logger.warning("lightgbm 未安装")
        return None
    model = lgb.Booster(model_file=path)
    logger.info(f"粗排模型已加载: {path}")
    return model


def lgb_rank(
    candidates: List[Dict],
    top_n: int = 200,
    model_path: str = MODEL_PATH,
) -> List[Dict]:
    """
    LightGBM 粗排：快速筛掉明显不匹配的岗位。

    :param candidates: 召回阶段 ~300 个候选
    :param top_n: 粗排保留数量（默认 200，供精排使用）
    :param model_path: 模型文件路径
    :return: 粗排后的 ~200 个候选
    """
    if not candidates:
        return []

    model = load_model(model_path)
    if model is None:
        logger.warning("粗排模型不存在，回退到规则排序")
        return rule_rank(candidates, top_n=top_n)

    features = _extract_features(candidates)
    proba = model.predict(features)
    model_scores = proba[:, 2] * 2.0 + proba[:, 1] * 1.0

    result = []
    for idx, job in enumerate(candidates):
        result.append({**job, "coarse_score": round(float(model_scores[idx]), 4)})

    result.sort(key=lambda x: x["coarse_score"], reverse=True)
    return result[:top_n]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "..")
    from ranking.data_generator import generate_training_data, print_data_summary
    from pipeline import recall_phase
    from mock_data import (
        get_mock_user_skills, get_mock_user_education, get_mock_user_city,
        get_mock_user_salary, get_mock_user_id,
        get_mock_jobs, get_mock_user_item_matrix, get_mock_vectors,
    )

    print("=" * 60)
    print("LightGBM 排序模块测试")
    print("=" * 60)

    # 1. 召回——用真实向量
    from embedding import train_from_mock_data
    candidates, _ = recall_phase(
        get_mock_user_skills(), get_mock_user_id(),
        get_mock_user_item_matrix(), get_mock_jobs(count=500),
        *train_from_mock_data(),
        user_education=get_mock_user_education(),
        user_city=get_mock_user_city(),
        user_salary_expect=get_mock_user_salary(),
    )
    print(f"召回产出: {len(candidates)} 个候选")

    # 2. 生成训练数据
    features, labels = generate_training_data(candidates, sample_size=50000)
    print_data_summary(features, labels)

    # 3. 训练模型
    model = train_model(features, labels)
    save_model(model)

    # 4. 模型粗排（输出 ~200 个）
    top200 = lgb_rank(candidates, top_n=200)
    print(f"\n粗排后: {len(top200)} 个候选")

    print(f"\n粗排 TOP 10:")
    print("-" * 70)
    print(f"{'排名':<4} {'岗位ID':<10} {'标题':<18} {'粗排分':<8} {'城市':<6}")
    print("-" * 70)
    for rank, job in enumerate(top200[:10], 1):
        print(f"{rank:<4} {job['id']:<10} {job['title']:<18} "
              f"{job.get('coarse_score', 0):<8} {job.get('city', '-'):<6}")
