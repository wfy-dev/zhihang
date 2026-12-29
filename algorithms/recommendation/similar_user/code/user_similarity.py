# algorithms/recommendation/similar-user/user_similarity.py
# 特征向量构建 + 余弦相似度计算 + Top-K 筛选
# 负责人：fky
# 创建时间:2026-5-24
import math


def build_feature_vector(user):
    """
    构建用户特征向量
    输入：用户字典（含 ability_scores、skills、education）
    输出：标准化特征向量（list of float）

    特征维度说明：
    - 维度 0-4：五维能力分数（归一化到 0-1）
    - 维度 5：学历编码（本科=0.5，硕士=0.8，博士=1.0）
    - 维度 6-N：技能标签 one-hot 编码
    """
    vector = []

    # 1. 五维能力分数归一化
    scores = user["ability_scores"]
    vector.append(scores["skill"] / 100.0)
    vector.append(scores["project"] / 100.0)
    vector.append(scores["communication"] / 100.0)
    vector.append(scores["learning"] / 100.0)
    vector.append(scores["pressure"] / 100.0)

    # 2. 学历编码
    education_map = {"本科": 0.5, "硕士": 0.8, "博士": 1.0, "大专": 0.3}
    vector.append(education_map.get(user["education"], 0.5))

    # 3. 技能标签 one-hot 编码（基于全局技能库）
    all_skills = get_all_skills()
    user_skills = set(user["skills"])
    for skill in all_skills:
        vector.append(1.0 if skill in user_skills else 0.0)

    return vector


def get_all_skills():
    """
    获取全局技能库（按字母序固定顺序，保证向量维度一致）
    后续可从数据库或配置文件读取
    """
    return sorted([
        "Java", "Python", "JavaScript", "TypeScript",
        "Spring Boot", "Spring Cloud", "MyBatis",
        "Vue", "React", "Node.js", "HTML", "CSS",
        "MySQL", "Redis", "Docker", "K8s", "Kafka", "Linux",
        "PyTorch", "TensorFlow", "机器学习", "深度学习", "推荐系统",
        "Selenium", "JMeter", "自动化测试", "测试用例设计",
        "产品设计", "Figma", "Axure", "用户研究", "项目管理", "敏捷开发",
        "数据分析", "SQL", "微服务"
    ])


def cosine_similarity(vec_a, vec_b):
    """
    计算两个向量的余弦相似度
    输入：vec_a, vec_b（list of float）
    输出：相似度分数（0-1）
    """
    if len(vec_a) != len(vec_b):
        raise ValueError(f"向量维度不一致：{len(vec_a)} vs {len(vec_b)}")

    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


def get_top_k_similar(target_user, all_users, k=10):
    """
    从全量用户中筛选 Top-K 相似用户
    输入：
        target_user：目标用户字典
        all_users：全量用户列表
        k：返回的相似用户数量
    输出：
        Top-K 相似用户列表，每项含 user_id, real_name, similarity, desired_job
    """
    target_vector = build_feature_vector(target_user)

    similarities = []
    for user in all_users:
        if user["user_id"] == target_user["user_id"]:
            continue
        # 构建用户画像
        user_vector = build_feature_vector(user)
        # 计算当前user与目标user的相似度
        sim = cosine_similarity(target_vector, user_vector)
        # 将相似度和用户信息存储到列表中
        similarities.append({
            "user_id": user["user_id"],
            "real_name": user["real_name"],
            "similarity": round(sim, 4),
            "desired_job": user["desired_job"]
        })

    # 按相似度降序排序，取 Top-K  ↓隐藏函数,表示用字典这这个值来排序   ↓倒序
    similarities.sort(key=lambda x: x["similarity"], reverse=True)
    return similarities[:k]