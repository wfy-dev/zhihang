"""学习资源库模块。

提供本地学习资源数据，根据能力差距智能匹配推荐资源。
"""

import json
from pathlib import Path
from typing import Any

# 数据文件路径
DATA_DIR = Path(__file__).parent / "data"
RESOURCES_FILE = DATA_DIR / "learning_resources.json"


def load_learning_resources() -> dict[str, list[dict]]:
    """从JSON文件加载学习资源数据。
    
    Returns:
        按能力维度分组的资源字典
    """
    if not RESOURCES_FILE.exists():
        return {}
    
    content = RESOURCES_FILE.read_text(encoding="utf-8")
    return json.loads(content)


def search_resources(
    dimension: str,
    gap_score: float,
) -> list[dict]:
    """搜索匹配的学习资源。
    
    Args:
        dimension: 能力维度（professional_skill, project_experience等）
        gap_score: 差距分数（绝对值，越大表示差距越大）
    
    Returns:
        匹配的资源列表，按难度筛选后返回最多5个
    """
    all_resources = load_learning_resources()
    resources = all_resources.get(dimension, [])
    
    if not resources:
        return []
    
    # 根据差距大小筛选难度
    if gap_score > 20:
        # 差距大，推荐基础资源
        suitable = [r for r in resources if r["difficulty"] in ["beginner", "intermediate"]]
    elif gap_score > 10:
        # 差距中等，推荐进阶资源
        suitable = [r for r in resources if r["difficulty"] == "intermediate"]
    else:
        # 差距小，推荐高级资源
        suitable = [r for r in resources if r["difficulty"] == "advanced"]
    
    # 如果没有合适的难度，返回所有资源
    if not suitable:
        suitable = resources
    
    # 按预计时间排序（短的优先）
    suitable.sort(key=lambda r: r.get("estimated_hours", 999))
    
    # 最多返回5个
    return suitable[:5]


def get_resource_by_id(resource_id: str) -> dict | None:
    """根据ID获取资源详情。
    
    Args:
        resource_id: 资源ID
    
    Returns:
        资源字典，如果找不到则返回None
    """
    all_resources = load_learning_resources()
    
    for dimension, resources in all_resources.items():
        for resource in resources:
            if resource["id"] == resource_id:
                return resource
    
    return None


def list_resource_types() -> list[str]:
    """列出所有资源类型。
    
    Returns:
        资源类型列表
    """
    return ["course", "project", "exercise", "interview_prep"]
