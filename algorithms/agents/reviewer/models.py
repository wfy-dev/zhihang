"""
面试评分数据模型 - 严格的四维度扣分制评分体系
"""
from pydantic import BaseModel, Field
from typing import List


class DimensionScore(BaseModel):
    """单个维度的评分详情"""
    score: float = Field(
        ...,
        ge=0.0,
        le=25.0,
        description="该维度得分 (0-25分)"
    )
    reason: str = Field(
        ...,
        description="该维度扣分或得分的具体原因，必须指出缺失了哪些核心概念"
    )
    keywords_found: List[str] = Field(
        default_factory=list,
        description="在回答中检测到的核心技术关键词"
    )
    keywords_missing: List[str] = Field(
        default_factory=list,
        description="应该出现但未出现的核心技术关键词"
    )


class InterviewReport(BaseModel):
    """完整的面试报告"""
    # 四个核心维度
    relevance: DimensionScore = Field(
        ...,
        description="相关性评分：回答与问题的语义相似度"
    )
    professionalism: DimensionScore = Field(
        ...,
        description="专业度评分：核心技术关键词覆盖率"
    )
    structure: DimensionScore = Field(
        ...,
        description="逻辑结构评分：STAR原则、逻辑词使用"
    )
    completeness: DimensionScore = Field(
        ...,
        description="完整度评分：考点覆盖情况"
    )

    # 总分
    total_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="四个维度分数相加的总分 (0-100分)"
    )

    # 详细评价
    summary: str = Field(
        ...,
        description="会话摘要与整体评价，必须客观严厉"
    )

    improvement_suggestions: List[str] = Field(
        default_factory=list,
        description="具体的改进建议列表"
    )

    # 元数据
    semantic_similarity: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="回答与标准答案的语义相似度 (Embedding余弦相似度)"
    )
    keyword_coverage: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="核心技术关键词覆盖率"
    )


class QuestionEvaluation(BaseModel):
    """单道面试题的评估结果"""
    question_id: str = Field(..., description="问题ID")
    phase: str = Field(..., description="面试阶段")
    question_text: str = Field(..., description="问题内容")
    user_answer: str = Field(..., description="用户回答")

    # 评分
    evaluation: InterviewReport = Field(..., description="该题的详细评分")

    # 是否通过
    passed: bool = Field(
        ...,
        description="该题是否通过（总分>=60且每个维度>=12）"
    )
