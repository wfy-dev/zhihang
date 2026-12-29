from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from algorithms.agents.planner.job_profiles import get_job_requirements


_GAP_DIMENSION_ORDER = (
    "professional_skill",
    "project_experience",
    "communication",
    "learning_ability",
    "pressure_resistance",
    "career_fit",
)

_DEFAULT_EXPECTED_TARGET_SCORES = {
    "professional_skill": 82.0,
    "project_experience": 80.0,
    "communication": 78.0,
    "learning_ability": 82.0,
    "pressure_resistance": 76.0,
    "career_fit": 78.0,
}


def build_diagnosis_report(
    *,
    interview_session: dict[str, Any],
    user_id: str,
    target_job_title: str,
    request_id: str,
) -> dict[str, Any]:
    if not isinstance(interview_session, dict) or not interview_session:
        raise ValueError("interview_session 必须是非空字典")
    if not user_id or not isinstance(user_id, str):
        raise ValueError("user_id 必须是非空字符串")
    if not target_job_title or not isinstance(target_job_title, str):
        raise ValueError("target_job_title 必须是非空字符串")
    if not request_id or not isinstance(request_id, str):
        raise ValueError("request_id 必须是非空字符串")

    # 尝试使用新的评审Agent进行严格评分
    question_records = interview_session.get("question_records", [])
    
    if question_records and len(question_records) > 0:
        # 有实际问答记录，使用评审Agent重新评分
        try:
            from algorithms.agents.reviewer.service import get_review_agent
            
            review_agent = get_review_agent()
            
            # 对每个问题进行评分
            evaluated_questions = []
            dimension_totals = {
                "professional_skill": 0.0,
                "project_experience": 0.0,
                "communication": 0.0,
                "learning_ability": 0.0,
                "pressure_resistance": 0.0,
            }
            total_score_sum = 0.0
            count = 0
            
            for q_record in question_records:
                question_text = q_record.get("question", "")
                user_answer = q_record.get("answer", "")
                
                # 调用评审Agent评估
                import asyncio
                evaluation_report = asyncio.run(
                    review_agent.evaluate_answer(
                        question=question_text,
                        user_answer=user_answer,
                        job_title=target_job_title,
                    )
                )
                
                # 将四维度分数映射到五个能力维度
                # relevance + professionalism -> professional_skill
                # structure -> communication
                # completeness -> project_experience
                # semantic_similarity -> learning_ability
                # keyword_coverage -> pressure_resistance
                
                mapped_scores = _map_review_scores_to_dimensions(evaluation_report)
                
                for dim, score in mapped_scores.items():
                    if dim in dimension_totals:
                        dimension_totals[dim] += score
                
                total_score_sum += evaluation_report.total_score
                count += 1
                
                evaluated_questions.append({
                    **q_record,
                    "evaluation": evaluation_report.model_dump(),
                    "passed": evaluation_report.total_score >= 60,
                })
            
            # 计算平均分
            if count > 0:
                normalized_scores = {
                    dim: round(score / count, 1)
                    for dim, score in dimension_totals.items()
                }
                overall_score = round(total_score_sum / count, 1)
            else:
                normalized_scores = _normalize_dimension_scores({})
                overall_score = 0.0
            
            # 更新面试会话数据
            interview_session["dimension_scores"] = normalized_scores
            interview_session["overall_score"] = overall_score
            interview_session["question_records"] = evaluated_questions
            
        except Exception as e:
            # 如果评审Agent失败，回退到原有逻辑
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"评审Agent执行失败，回退到默认评分: {e}")
            normalized_scores = _normalize_dimension_scores(interview_session.get("dimension_scores", {}))
            overall_score = _clamp_score(interview_session.get("overall_score", 0.0))
    else:
        # 没有问答记录，使用原有逻辑
        normalized_scores = _normalize_dimension_scores(interview_session.get("dimension_scores", {}))
        overall_score = _clamp_score(interview_session.get("overall_score", 0.0))
    
    current_scores = _build_current_gap_scores(normalized_scores, overall_score)
    expected_scores = _resolve_expected_target_scores(target_job_title)
    gap_details = _build_gap_details(current_scores, expected_scores)
    positive_gap_dimensions = [item["dimension"] for item in gap_details if item.get("gap_score", 0.0) > 0]
    if positive_gap_dimensions:
        top_gap_dimensions = positive_gap_dimensions[:2]
    elif gap_details:
        top_gap_dimensions = [str(gap_details[0].get("dimension") or "professional_skill")]
    else:
        top_gap_dimensions = ["professional_skill"]

    return {
        "report_id": f"diag_{uuid4().hex[:12]}",
        "session_id": str(interview_session.get("session_id", "")),
        "user_id": user_id,
        "generated_at": _iso_now(),
        "overall_score": overall_score,
        "dimension_scores": normalized_scores,
        "top_gap_dimensions": top_gap_dimensions,
        "gap_details": gap_details,
        "improvement_suggestions": _build_suggestions(top_gap_dimensions, target_job_title),
        "updated_profile": {"target_role": target_job_title, "request_id": request_id},
    }


def _map_review_scores_to_dimensions(review_report) -> dict[str, float]:
    """
    将评审Agent的四维度分数映射到五个能力维度
    
    Args:
        review_report: InterviewReport对象
        
    Returns:
        映射后的五维度分数字典
    """
    # 获取各维度分数（0-25分制）
    relevance = review_report.relevance.score
    professionalism = review_report.professionalism.score
    structure = review_report.structure.score
    completeness = review_report.completeness.score
    
    # 映射规则：
    # professional_skill = (relevance + professionalism) / 2 * 4 (转换为0-100分)
    # project_experience = completeness * 4
    # communication = structure * 4
    # learning_ability = semantic_similarity * 100
    # pressure_resistance = keyword_coverage * 100
    
    return {
        "professional_skill": round((relevance + professionalism) / 2 * 4, 1),
        "project_experience": round(completeness * 4, 1),
        "communication": round(structure * 4, 1),
        "learning_ability": round(review_report.semantic_similarity * 100, 1),
        "pressure_resistance": round(review_report.keyword_coverage * 100, 1),
    }


def _normalize_dimension_scores(raw_scores: Any) -> dict[str, float]:
    source = raw_scores if isinstance(raw_scores, dict) else {}
    pressure_score = source.get("pressure_resistance", source.get("pressure_resilience", 0.0))
    return {
        "professional_skill": _clamp_score(source.get("professional_skill", 0.0)),
        "project_experience": _clamp_score(source.get("project_experience", 0.0)),
        "communication": _clamp_score(source.get("communication", 0.0)),
        "learning_ability": _clamp_score(source.get("learning_ability", 0.0)),
        "pressure_resistance": _clamp_score(pressure_score),
    }


def _build_current_gap_scores(
    dimension_scores: dict[str, float],
    overall_score: float,
) -> dict[str, float]:
    return {
        "professional_skill": _clamp_score(dimension_scores.get("professional_skill", 0.0)),
        "project_experience": _clamp_score(dimension_scores.get("project_experience", 0.0)),
        "communication": _clamp_score(dimension_scores.get("communication", 0.0)),
        "learning_ability": _clamp_score(dimension_scores.get("learning_ability", 0.0)),
        "pressure_resistance": _clamp_score(dimension_scores.get("pressure_resistance", 0.0)),
        "career_fit": _clamp_score(overall_score),
    }


def _resolve_expected_target_scores(target_job_title: str) -> dict[str, float]:
    expected_scores = dict(_DEFAULT_EXPECTED_TARGET_SCORES)
    profile = get_job_requirements(target_job_title)
    required_abilities = profile.get("required_abilities") if isinstance(profile, dict) else None
    if not isinstance(required_abilities, dict):
        return expected_scores

    for key, value in required_abilities.items():
        normalized_key = str(key).strip().lower()
        if normalized_key == "pressure_resilience":
            normalized_key = "pressure_resistance"
        if normalized_key not in expected_scores:
            continue
        expected_scores[normalized_key] = _clamp_score(value)
    return expected_scores


def _build_gap_details(
    current_scores: dict[str, float],
    expected_scores: dict[str, float],
) -> list[dict[str, Any]]:
    details: list[dict[str, Any]] = []
    for dim in _GAP_DIMENSION_ORDER:
        current = _clamp_score(current_scores.get(dim, 0.0))
        expected = _clamp_score(expected_scores.get(dim, _DEFAULT_EXPECTED_TARGET_SCORES.get(dim, 75.0)))
        details.append(
            {
                "dimension": dim,
                "current_score": current,
                "expected_score": expected,
                "gap_score": round(max(expected - current, 0.0), 1),
            }
        )
    details.sort(key=lambda item: item["gap_score"], reverse=True)
    return details


def _build_suggestions(dimensions: list[str], target_job_title: str) -> list[dict[str, Any]]:
    templates = {
        "professional_skill": (
            "补齐核心技术深度",
            [
                "按岗位核心技术栈补齐 1 个中等复杂度实战任务。",
                "每周复盘一次关键技术点并输出笔记。",
            ],
        ),
        "project_experience": (
            "强化项目复盘表达",
            [
                "准备至少 2 个 STAR 项目故事并覆盖问题-方案-结果。",
                "补充量化指标（耗时、吞吐、稳定性）说明业务价值。",
            ],
        ),
        "communication": (
            "提升结构化表达",
            [
                "回答先结论后细节，控制在 2-3 分钟内。",
                "每次回答结尾补充风险与取舍点。",
            ],
        ),
        "learning_ability": (
            "提升学习迁移效率",
            [
                "每周完成一个与目标岗位相关的微型实践。",
                "将新知识沉淀为可复用模板并复盘应用场景。",
            ],
        ),
        "pressure_resistance": (
            "增强高压场景稳定性",
            [
                "进行限时问答练习，记录答题时长与完整度。",
                "在模拟追问场景下保持结构化回答节奏。",
            ],
        ),
        "career_fit": (
            "提升岗位匹配度",
            [
                "对照目标岗位关键技能清单，补齐至少 2 项能力证据。",
                "梳理岗位要求与个人经历映射，形成一页式岗位匹配说明。",
            ],
        ),
    }

    suggestions: list[dict[str, Any]] = []
    for dim in dimensions:
        title, action_items = templates.get(dim, templates["professional_skill"])
        suggestions.append(
            {
                "dimension": dim,
                "title": f"{title}（{target_job_title}）",
                "action_items": action_items,
            }
        )
    return suggestions or [
        {
            "dimension": "professional_skill",
            "title": f"补齐核心技术深度（{target_job_title}）",
            "action_items": ["按岗位核心技术栈补齐 1 个中等复杂度实战任务。"],
        }
    ]


def _clamp_score(value: Any) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0
    return round(max(min(score, 100.0), 0.0), 1)


def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
