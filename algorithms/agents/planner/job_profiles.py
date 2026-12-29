"""岗位要求数据库模块。

提供预设岗位的能力要求数据，用于与用户能力进行对比分析。
"""

import json
from pathlib import Path
from typing import Any

# 数据文件路径
DATA_DIR = Path(__file__).parent / "data"
JOB_PROFILES_FILE = DATA_DIR / "job_profiles.json"

# 通用岗位要求（默认值）
GENERIC_JOB_PROFILE = {
    "job_title": "通用岗位",
    "required_abilities": {
        "professional_skill": 75,
        "project_experience": 70,
        "communication": 70,
        "learning_ability": 75,
        "pressure_resistance": 70,
        "career_fit": 75,
    },
    "key_skills": [],
    "typical_projects": [],
    "difficulty_level": "medium",
}


def load_job_profiles() -> dict[str, Any]:
    """从JSON文件加载岗位要求数据。
    
    Returns:
        岗位要求字典
    """
    if not JOB_PROFILES_FILE.exists():
        return {}
    
    content = JOB_PROFILES_FILE.read_text(encoding="utf-8")
    return json.loads(content)


def get_job_requirements(job_title: str) -> dict[str, Any]:
    """获取岗位要求。
    
    Args:
        job_title: 岗位名称
    
    Returns:
        岗位要求字典，如果找不到则返回通用标准
    """
    profiles = load_job_profiles()
    
    # 尝试精确匹配
    if job_title in profiles:
        return profiles[job_title]
    
    # 尝试模糊匹配（包含关键词）
    for title, profile in profiles.items():
        if job_title in title or title in job_title:
            return profile
    
    # 返回通用标准
    return GENERIC_JOB_PROFILE


def list_available_jobs() -> list[str]:
    """列出所有可用的岗位名称。
    
    Returns:
        岗位名称列表
    """
    profiles = load_job_profiles()
    return list(profiles.keys())
