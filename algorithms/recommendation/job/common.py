"""
公共常量与工具函数：统一跨模块使用的映射、计算公式。

避免在 recall/ranking 各子模块中重复定义相同的常量/逻辑。
"""
from typing import List, Dict, Optional
import numpy as np

# ═══════════════ 学历等级映射（统一） ═══════════════
EDUCATION_LEVELS: Dict[str, int] = {
    "博士": 5,
    "硕士": 4,
    "本科": 3,
    "大专": 2,
    "高中": 1,
    "高中及以下": 1,
}

# ═══════════════ 技能权重表 ═══════════════
SKILL_WEIGHTS: Dict[str, float] = {
    # 后端
    "Java": 1.5, "Spring Boot": 1.3, "MySQL": 1.2, "Redis": 1.1,
    "Python": 1.5, "Django": 1.3, "Flask": 1.2, "FastAPI": 1.2,
    "Go": 1.4, "Kubernetes": 1.3, "Docker": 1.2, "微服务": 1.3,
    # 前端
    "Vue": 1.5, "React": 1.5, "TypeScript": 1.3, "JavaScript": 1.2,
    "HTML": 0.8, "CSS": 0.8,
    # 算法
    "机器学习": 1.5, "深度学习": 1.5, "NLP": 1.4, "CV": 1.4,
    "PyTorch": 1.3, "TensorFlow": 1.3, "scikit-learn": 1.2,
    # 通用
    "Linux": 1.1, "Git": 1.0, "SQL": 1.2, "NoSQL": 1.1,
}

# ═══════════════ 城市层级 ═══════════════
TIER_1 = {"北京", "上海", "深圳", "广州"}
NEW_TIER_1 = {"杭州", "成都", "武汉", "西安", "南京", "苏州", "重庆", "天津", "郑州", "长沙", "东莞", "青岛"}

# ═══════════════ 岗位类型关键词映射 ═══════════════
JOB_TYPE_KEYWORDS: Dict[str, List[str]] = {
    "后端": ["后端", "Java", "Go", "Python", "PHP", "服务端", "Node.js", "Ruby", ".NET", "Scala", "全栈"],
    "前端": ["前端", "Vue", "React", "Angular", "JavaScript", "H5", "iOS", "Android", "移动端", "小程序"],
    "算法": ["算法", "机器学习", "深度学习", "AI", "NLP", "CV", "计算机视觉", "自然语言"],
    "数据": ["数据分析", "数据挖掘", "数据仓库", "数据开发", "大数据", "数据工程师"],
    "测试": ["测试", "QA", "质量保障"],
    "运维": ["运维", "SRE", "DevOps", "运维开发", "安全"],
    "产品": ["产品经理", "产品专员", "产品助理", "技术经理"],
    "底层": ["嵌入式", "C++", "底层"],
    "DBA":  ["数据库管理员", "DBA", "数据库"],
}

# ═══════════════ 特征提取（统一，lgb / deepfm / data_generator 共用） ═══════════════

def extract_ranking_features(candidates: List[Dict]) -> np.ndarray:
    """从候选岗位列表中提取 7 维排序特征矩阵。
    特征：技能分 | 学历分 | 城市分 | 薪资分 | 召回分 | 热度分 | 是否有发布时间
    """
    rows = []
    for job in candidates:
        detail = job.get("detail", {})
        recall_score = job.get("recall_score", 0)
        rows.append([
            detail.get("skill_score", recall_score),
            detail.get("edu_score", 1.0),
            detail.get("city_score", 1.0),
            detail.get("salary_score", 1.0),
            recall_score,
            _compute_hot_score(job.get("view_count", 0), job.get("apply_count", 0)),
            float(job.get("created_at") is not None),
        ])
    return np.array(rows, dtype=np.float32)


def _compute_hot_score(view_count: int, apply_count: int, cap: float = 2000.0) -> float:
    """热度分计算（统一公式，避免5处重复）"""
    return min(1.0, (view_count * 0.3 + apply_count * 0.7) / cap)


# ═══════════════ 岗位类型提取 ═══════════════

def extract_job_type(title: str) -> str:
    """从岗位标题提取类型标签"""
    for jtype, keywords in JOB_TYPE_KEYWORDS.items():
        if any(kw in title for kw in keywords):
            return jtype
    return "其他"
