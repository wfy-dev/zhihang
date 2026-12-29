"""
Embedding 向量生成器：用 TF-IDF 将技能标签转为向量。

使用方法：
  1. 训练/加载向量化器
  2. 传入技能列表 → 返回向量

替换 mock_data.py 中的随机向量，使向量召回的排名有实际意义。
"""
from typing import List, Dict, Optional, Tuple
import os
import pickle
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")


def _skills_to_text(skills: List[str]) -> str:
    """将技能列表转为空格分隔的文本"""
    return " ".join(skills)


def build_vectorizer(all_skills_texts: List[str]) -> TfidfVectorizer:
    """
    从所有技能文本中训练 TF-IDF 向量化器。

    :param all_skills_texts: 所有岗位的技能文本列表，如 ["Java Spring Boot MySQL", "Python Django"]
    :return: 训练好的 TfidfVectorizer
    """
    vec = TfidfVectorizer(
        analyzer="word",
        token_pattern=r"(?u)\b\w+\b",
        max_features=128,
    )
    vec.fit(all_skills_texts)
    return vec


def save_vectorizer(vec: TfidfVectorizer, path: str = VECTORIZER_PATH):
    """保存向量化器到文件"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(vec, f)


def load_vectorizer(path: str = VECTORIZER_PATH) -> Optional[TfidfVectorizer]:
    """从文件加载向量化器"""
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return pickle.load(f)


def skills_to_vector(skills: List[str], vec: TfidfVectorizer) -> np.ndarray:
    """将技能列表转为向量（归一化后）"""
    text = _skills_to_text(skills)
    v = vec.transform([text]).toarray()[0].astype(np.float32)
    norm = np.linalg.norm(v)
    if norm > 0:
        v = v / norm
    return v


def build_job_vectors(jobs: List[Dict],
                      vec: TfidfVectorizer) -> Dict[str, np.ndarray]:
    """
    批量构建岗位向量字典。

    :param jobs: 岗位列表
    :param vec: 已训练的向量化器
    :return: {job_id: vector}
    """
    job_vectors = {}
    for job in jobs:
        skills = job.get("required_skills", [])
        if skills:
            job_vectors[job["id"]] = skills_to_vector(skills, vec)
    return job_vectors


def train_from_mock_data() -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """
    从 mock 数据训练并返回用户向量和岗位向量。
    供 pipeline.py 和 server.py 替换 get_mock_vectors() 使用。
    """
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from mock_data import get_mock_user_skills, get_mock_jobs

    # 1. 收集所有技能文本
    user_skills = get_mock_user_skills()
    jobs = get_mock_jobs(count=500)

    all_texts = [_skills_to_text(user_skills)]
    for job in jobs:
        all_texts.append(_skills_to_text(job.get("required_skills", [])))

    # 2. 训练向量化器
    vec = build_vectorizer(all_texts)
    save_vectorizer(vec)

    # 3. 生成向量
    user_vector = skills_to_vector(user_skills, vec)
    job_vectors = build_job_vectors(jobs, vec)

    return user_vector, job_vectors


if __name__ == "__main__":
    print("=" * 50)
    print("Embedding 向量生成器测试")
    print("=" * 50)

    user_vec, job_vecs = train_from_mock_data()
    print(f"\n用户技能: ['Python', 'Java', 'Spring Boot', 'MySQL', 'Redis', 'Docker', 'Linux']")
    print(f"用户向量维度: {user_vec.shape}")
    print(f"岗位向量数量: {len(job_vecs)}")

    # 展示几个岗位向量
    print("\n部分岗位向量（前8维）:")
    for jid, vec in list(job_vecs.items())[:5]:
        print(f"  {jid}: [{', '.join(f'{x:.3f}' for x in vec[:8])}...]")
