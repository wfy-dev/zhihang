"""
DeepFM 精排模型：用 PyTorch 对粗排候选进行精细排序。

职责：
- 输入：粗排阶段 ~200 个候选
- 输出：精排后 TOP 20 个岗位
- 模型不存在时自动回退到规则排序

注：当前只有 7 维特征，DeepFM 的稀疏特征优势无法发挥，
因此实际使用的是简化版 DNN。特征丰富后可扩展为完整 DeepFM。
"""
from typing import List, Dict, Optional
import os
import numpy as np
import logging

from ranking.rule_rank import rule_rank

logger = logging.getLogger("job_ranking")

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
MODEL_PATH = os.path.join(MODEL_DIR, "deepfm_model.pt")

INPUT_DIM = 7
HIDDEN_DIM = 64
NUM_CLASSES = 3


def _extract_features(candidates: List[Dict]) -> np.ndarray:
    """提取特征矩阵（统一入口）"""
    from common import extract_ranking_features
    return extract_ranking_features(candidates).astype(np.float32)


def _build_model():
    """构建 DNN 模型（简化版 DeepFM）"""
    import torch
    import torch.nn as nn

    class DeepFM(nn.Module):
        """简化版 DeepFM：FM 部分 + DNN 部分"""
        def __init__(self):
            super().__init__()
            # FM 一阶
            self.fm_linear = nn.Linear(INPUT_DIM, 1)
            # FM 二阶交叉
            self.fm_factor = nn.Parameter(torch.randn(INPUT_DIM, 10) * 0.01)
            # DNN
            self.dnn = nn.Sequential(
                nn.Linear(INPUT_DIM, HIDDEN_DIM),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(HIDDEN_DIM, HIDDEN_DIM // 2),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(HIDDEN_DIM // 2, NUM_CLASSES),
            )

        def forward(self, x):
            # FM 一阶
            fm_first = self.fm_linear(x)
            # FM 二阶（交叉特征）
            sum_squared = (x @ self.fm_factor).pow(2).sum(1, keepdim=True)
            squared_sum = (x.pow(2) @ self.fm_factor.pow(2)).sum(1, keepdim=True)
            fm_second = 0.5 * (sum_squared - squared_sum)
            # DNN
            dnn_out = self.dnn(x)
            return fm_first + fm_second + dnn_out

    return DeepFM()


def train_model(features: np.ndarray, labels: np.ndarray) -> object:
    """训练 DeepFM 精排模型"""
    try:
        import torch
    except ModuleNotFoundError:
        logger.error("PyTorch 未安装，无法训练精排模型。请执行: pip install torch --index-url https://download.pytorch.org/whl/cpu")
        return None

    import torch.nn as nn
    import torch.optim as optim

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = _build_model().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    X = torch.tensor(features, dtype=torch.float32).to(device)
    y = torch.tensor(labels, dtype=torch.long).to(device)

    batch_size = 256
    n_samples = len(X)
    n_epochs = 20

    logger.info("开始训练 DeepFM 精排模型...")
    model.train()
    for epoch in range(n_epochs):
        perm = torch.randperm(n_samples)
        X_shuffled, y_shuffled = X[perm], y[perm]
        total_loss = 0
        for i in range(0, n_samples, batch_size):
            batch_X = X_shuffled[i:i + batch_size]
            batch_y = y_shuffled[i:i + batch_size]
            optimizer.zero_grad()
            outputs = model(batch_X)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        logger.info(f"  Epoch {epoch + 1}/{n_epochs}  loss={total_loss / (n_samples / batch_size):.4f}")

    logger.info("DeepFM 精排模型训练完成")
    return model


def save_model(model, path: str = MODEL_PATH):
    import torch
    os.makedirs(os.path.dirname(path), exist_ok=True)
    torch.save(model.state_dict(), path)
    logger.info(f"精排模型已保存到 {path}")


def load_model(path: str = MODEL_PATH) -> Optional[object]:
    if not os.path.exists(path):
        logger.warning(f"精排模型文件不存在: {path}")
        return None
    try:
        import torch
    except ModuleNotFoundError:
        logger.warning("PyTorch 未安装")
        return None
    model = _build_model()
    model.load_state_dict(torch.load(path, map_location="cpu"))
    model.eval()
    logger.info(f"精排模型已加载: {path}")
    return model


def deepfm_rank(
    candidates: List[Dict],
    top_n: int = 20,
    model_path: str = MODEL_PATH,
) -> List[Dict]:
    """
    DeepFM 精排入口。

    :param candidates: 粗排阶段 ~200 个候选
    :param top_n: TOP N（默认 20）
    :param model_path: 模型文件路径
    :return: 精排后的 TOP N
    """
    if not candidates:
        return []

    model = load_model(model_path)
    if model is None:
        logger.warning("精排模型不存在，回退到规则排序")
        return rule_rank(candidates, top_n=top_n)

    import torch
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)

    features = _extract_features(candidates)
    X = torch.tensor(features, dtype=torch.float32).to(device)

    with torch.no_grad():
        logits = model(X)
        probs = torch.softmax(logits, dim=1).cpu().numpy()

    # 综合分：投递×2 + 点击×1
    fine_scores = probs[:, 2] * 2.0 + probs[:, 1] * 1.0

    result = []
    for idx, job in enumerate(candidates):
        result.append({
            **job,
            "rank_score": round(float(fine_scores[idx]), 4),
            "rank_detail": {"fine_score": round(float(fine_scores[idx]), 4)},
        })

    result.sort(key=lambda x: x["rank_score"], reverse=True)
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
    print("DeepFM 精排模块测试")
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
    if model is not None:
        save_model(model)
        print("\n精排模型训练完成并已保存。")
    else:
        print("\n精排模型未训练，直接测试推理回退逻辑...")

    # 4. 精排（从召回结果直接排——演示精排效果）
    top10 = deepfm_rank(candidates, top_n=10)

    print(f"\nDeepFM 精排 TOP 10:")
    print("-" * 70)
    print(f"{'排名':<4} {'岗位ID':<10} {'标题':<18} {'精排分':<8} {'城市':<6}")
    print("-" * 70)
    for rank, job in enumerate(top10, 1):
        rd = job.get("rank_detail", {})
        print(f"{rank:<4} {job['id']:<10} {job['title']:<18} "
              f"{rd.get('fine_score', 0):<8} {job.get('city', '-'):<6}")
