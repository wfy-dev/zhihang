from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any


def _iso_days_ago(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).replace(microsecond=0).isoformat()


def get_mock_interview_experiences() -> list[dict[str, Any]]:
    return [
        {
            "exp_id": "exp_backend_001",
            "title": "字节后端一面：缓存击穿与一致性高频追问",
            "company": "字节跳动",
            "job_role": "后端开发工程师",
            "tags": ["后端", "python", "redis", "缓存", "高并发"],
            "covered_dimensions": ["professional_skill", "project_experience"],
            "publish_time": _iso_days_ago(3),
            "like_count": 268,
            "collect_count": 191,
            "ai_summary": "重点围绕 Redis 缓存一致性、击穿保护和数据库回源策略展开。",
            "high_frequency_questions": [
                "如何设计缓存与数据库双写一致性方案？",
                "缓存雪崩和击穿的区别是什么？",
                "在高并发场景如何限流与降级？",
            ],
        },
        {
            "exp_id": "exp_backend_002",
            "title": "阿里后端二面：服务治理与链路追踪",
            "company": "阿里巴巴",
            "job_role": "后端开发工程师",
            "tags": ["后端", "java", "微服务", "链路追踪", "服务治理"],
            "covered_dimensions": ["professional_skill", "communication"],
            "publish_time": _iso_days_ago(12),
            "like_count": 203,
            "collect_count": 146,
            "ai_summary": "面试聚焦微服务拆分边界、调用链追踪与故障定位表达能力。",
            "high_frequency_questions": [
                "为什么要做服务拆分，边界如何划分？",
                "如何定位线上链路慢请求？",
                "遇到跨团队协作故障你怎么沟通？",
            ],
        },
        {
            "exp_id": "exp_frontend_001",
            "title": "前端岗面经：性能优化与工程化体系",
            "company": "美团",
            "job_role": "前端开发工程师",
            "tags": ["前端", "react", "性能优化", "工程化"],
            "covered_dimensions": ["professional_skill", "learning_ability"],
            "publish_time": _iso_days_ago(8),
            "like_count": 152,
            "collect_count": 88,
            "ai_summary": "强调首屏优化、构建链路治理和持续学习的技术路线。",
            "high_frequency_questions": [
                "首屏白屏时间如何测量与优化？",
                "如何设计前端工程化规范？",
            ],
        },
        {
            "exp_id": "exp_backend_003",
            "title": "腾讯后台面经：项目深挖与复杂问题拆解",
            "company": "腾讯",
            "job_role": "后台开发工程师",
            "tags": ["后端", "go", "项目复盘", "系统设计", "沟通"],
            "covered_dimensions": ["project_experience", "communication"],
            "publish_time": _iso_days_ago(25),
            "like_count": 186,
            "collect_count": 133,
            "ai_summary": "从项目目标、技术决策到上线复盘，强调结构化表达。",
            "high_frequency_questions": [
                "你在项目中的核心贡献是什么？",
                "发生线上故障时如何快速止损？",
                "如何向非技术同学解释复杂方案？",
            ],
        },
        {
            "exp_id": "exp_algorithm_001",
            "title": "算法岗面经：特征工程与评估体系",
            "company": "快手",
            "job_role": "算法工程师",
            "tags": ["算法", "机器学习", "特征工程", "评估指标"],
            "covered_dimensions": ["professional_skill", "project_experience"],
            "publish_time": _iso_days_ago(16),
            "like_count": 141,
            "collect_count": 101,
            "ai_summary": "面向推荐算法岗位，重点考察特征设计与实验评估能力。",
            "high_frequency_questions": [
                "AUC 和 NDCG 适用于什么场景？",
                "如何判断线上指标波动是模型问题还是数据问题？",
            ],
        },
        {
            "exp_id": "exp_backend_004",
            "title": "后端岗 HR 面：压力管理与跨团队协作",
            "company": "京东",
            "job_role": "后端开发工程师",
            "tags": ["后端", "hr面", "压力管理", "沟通协作"],
            "covered_dimensions": ["communication", "pressure_resistance"],
            "publish_time": _iso_days_ago(5),
            "like_count": 119,
            "collect_count": 77,
            "ai_summary": "针对 HR 面场景，强调冲突处理、节奏管理与压力应对。",
            "high_frequency_questions": [
                "多任务冲突时你如何排序？",
                "如何处理跨团队协作中的分歧？",
            ],
        },
        {
            "exp_id": "exp_product_001",
            "title": "产品岗面经：需求拆解与数据驱动决策",
            "company": "B站",
            "job_role": "产品经理",
            "tags": ["产品", "需求分析", "数据分析", "沟通"],
            "covered_dimensions": ["communication", "career_fit"],
            "publish_time": _iso_days_ago(10),
            "like_count": 94,
            "collect_count": 62,
            "ai_summary": "包含需求优先级、数据验证闭环和跨团队推进方法。",
            "high_frequency_questions": [
                "需求优先级如何评估？",
                "功能上线后你看哪些指标？",
            ],
        },
        {
            "exp_id": "exp_backend_005",
            "title": "后端三面：数据库索引与SQL调优实战",
            "company": "滴滴",
            "job_role": "后端开发工程师",
            "tags": ["后端", "mysql", "sql", "索引", "调优"],
            "covered_dimensions": ["professional_skill", "learning_ability"],
            "publish_time": _iso_days_ago(35),
            "like_count": 173,
            "collect_count": 121,
            "ai_summary": "重点考察索引设计原则、慢 SQL 排查与性能优化取舍。",
            "high_frequency_questions": [
                "联合索引最左匹配原则如何理解？",
                "如何定位并优化慢 SQL？",
                "分库分表前你会先做哪些优化？",
            ],
        },
    ]
