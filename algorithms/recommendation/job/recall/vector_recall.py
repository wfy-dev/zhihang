"""
向量召回：将用户和岗位映射到同一向量空间，通过余弦相似度检索。

⚠️ 重要说明：
  本模块的召回质量完全取决于 Embedding 的质量。
  当前 mock_data 中使用随机向量，排名无实际意义。
  生产环境中需先训练好用户和岗位的 Embedding 模型（如 Word2Vec / BERT），
  并将真实向量传入。

优化说明：
- 使用 numpy 矩阵运算替代逐条 for 循环，性能大幅提升
- 增加 top_n 参数控制候选数量
- 增加向量维度校验
"""
from typing import List, Dict
import numpy as np


def vector_recall(
    user_vector: np.ndarray,
    job_vectors: Dict[str, np.ndarray],
    jobs: List[Dict],
    top_n: int = 200,
) -> List[Dict]:
    """
    基于向量余弦相似度进行召回（矩阵运算加速版）。

    :param user_vector: 用户的 Embedding 向量，形状 (dim,)
    :param job_vectors: 岗位 Embedding 字典 {job_id: vector}，形状 (dim,)
    :param jobs: 岗位列表
    :param top_n: 返回的候选数量上限
    :return: 召回结果列表，按相似度降序
    """
    if user_vector.ndim != 1:
        raise ValueError(f"user_vector 必须是一维数组，当前维度: {user_vector.ndim}")

    # 构建 job_id 列表和向量矩阵
    job_ids = list(job_vectors.keys())
    vec_dim = user_vector.shape[0]

    # 过滤掉向量维度不匹配的岗位
    valid_ids = []
    valid_vecs = []
    for jid in job_ids:
        v = job_vectors[jid]
        if v.shape == (vec_dim,):
            valid_ids.append(jid)
            valid_vecs.append(v)

    if not valid_ids:
        return []

    # 矩阵运算：所有相似度一步算出
    matrix = np.stack(valid_vecs)  # (N, dim)
    user_norm = np.linalg.norm(user_vector)
    if user_norm == 0:
        return []

    matrix_norms = np.linalg.norm(matrix, axis=1)  # (N,)
    # 避免除零
    valid_mask = matrix_norms > 0
    job_ids_arr = np.array(valid_ids)[valid_mask]
    matrix = matrix[valid_mask]
    matrix_norms = matrix_norms[valid_mask]

    if len(job_ids_arr) == 0:
        return []

    # 余弦相似度 = (user · matrix) / (|user| * |matrix|)
    dot_products = np.dot(matrix, user_vector)  # (N,)
    similarities = dot_products / (matrix_norms * user_norm)  # (N,)

    # 取 top_n
    top_k = min(top_n, len(similarities))
    top_indices = np.argsort(similarities)[-top_k:][::-1]

    # 映射回岗位信息
    job_map = {job["id"]: job for job in jobs}
    result = []
    for idx in top_indices:
        jid = job_ids_arr[idx]
        score = float(similarities[idx])
        if jid in job_map:
            result.append({
                **job_map[jid],
                "recall_score": round(score, 4),
                "recall_type": "vector",
            })

    return result
