"""
匹配度计算与推荐解释生成模块

职责：
- 计算岗位与用户的多维度匹配度 (0-100%)
- 生成自然语言推荐解释
- 提供技能匹配详情（已匹配/缺失/额外技能）

匹配维度与权重：
- 技能匹配: 40% — 用户技能 ∩ 岗位要求 / 岗位要求
- 学历匹配: 20% — 学历等级比较
- 城市匹配: 20% — 同城/一线互转/非一线
- 薪资匹配: 20% — 期望是否在范围内
"""
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
import logging

logger = logging.getLogger("job_explain")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
    logger.addHandler(handler)

from common import EDUCATION_LEVELS as EDU_LEVELS
from common import TIER_1, NEW_TIER_1


@dataclass
class MatchDetail:
    """单岗位匹配详情"""
    skill_score: float    # 技能匹配分 (0-100)
    edu_score: float      # 学历匹配分 (0-100)
    city_score: float     # 城市匹配分 (0-100)
    salary_score: float   # 薪资匹配分 (0-100)
    overall: float        # 综合分 (0-100)

    matched_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    extra_skills: List[str] = field(default_factory=list)

    summary: str = ""
    highlights: List[str] = field(default_factory=list)
    gaps: List[str] = field(default_factory=list)


def _calc_skill_score(job_skills: List[str], user_skills: List[str]) -> Tuple[float, List[str], List[str], List[str]]:
    """技能匹配：匹配上的/缺失的/额外的"""
    job_set = set(job_skills)
    user_set = set(user_skills)
    matched = list(job_set & user_set)
    missing = list(job_set - user_set)
    extra = list(user_set - job_set)

    if not job_set:
        return 100.0, matched, missing, extra
    score = len(matched) / len(job_set) * 100
    return round(score, 1), matched, missing, extra


def _calc_edu_score(job_edu: str, user_edu: Optional[str]) -> float:
    """学历匹配：用户学历 >= 岗位要求 → 满分，逐级扣 25 分"""
    if not user_edu:
        return 50.0
    job_lv = EDU_LEVELS.get(job_edu, 3)
    user_lv = EDU_LEVELS.get(user_edu, 3)
    if user_lv >= job_lv:
        return 100.0
    return max(0.0, 100.0 - (job_lv - user_lv) * 25)


def _calc_city_score(job_city: str, user_city: Optional[str]) -> float:
    """城市匹配：同城 100，同层级/跨一线-新一线 50，其他 30"""
    if not user_city or not job_city:
        return 50.0
    if user_city == job_city:
        return 100.0
    # 一线互转
    if user_city in TIER_1 and job_city in TIER_1:
        return 60.0
    # 新一线互转
    if user_city in NEW_TIER_1 and job_city in NEW_TIER_1:
        return 50.0
    # 一线 ↔ 新一线（北京→杭州、深圳→成都等）
    if (user_city in TIER_1 and job_city in NEW_TIER_1) or \
       (user_city in NEW_TIER_1 and job_city in TIER_1):
        return 50.0
    return 30.0


def _calc_salary_score(salary_min: int, salary_max: int, user_expect: Optional[int]) -> float:
    """薪资匹配：期望在范围内→100，略低仍可，远低或远高扣分"""
    if not user_expect:
        return 50.0
    if salary_max <= 0:
        # salary_max 无效时退化为只看 salary_min
        if salary_min > 0:
            return 100.0 if user_expect >= salary_min else max(60.0, user_expect / salary_min * 100)
        return 50.0
    if salary_min <= user_expect <= salary_max:
        return 100.0
    if user_expect < salary_min:
        gap = (salary_min - user_expect) / salary_min
        return round(max(60.0, 100.0 - gap * 80), 1)
    gap = (user_expect - salary_max) / user_expect
    return round(max(40.0, 100.0 - gap * 80), 1)


def calculate_match(
    job: Dict,
    user_skills: List[str],
    user_education: Optional[str] = None,
    user_city: Optional[str] = None,
    user_salary_expect: Optional[int] = None,
    weights: Optional[Dict[str, float]] = None,
) -> MatchDetail:
    """
    计算岗位与用户的匹配度。

    :param job:                   岗位信息（title, required_skills, required_education, city, salary_min, salary_max）
    :param user_skills:           用户技能列表
    :param user_education:        用户学历
    :param user_city:             用户期望城市
    :param user_salary_expect:    用户期望薪资(K)
    :param weights:               各维度权重
    :return:                      MatchDetail 对象
    """
    if weights is None:
        weights = {"skill": 0.40, "edu": 0.20, "city": 0.20, "salary": 0.20}

    job_skills = job.get("required_skills", [])
    job_edu = job.get("required_education", "本科")
    job_city = job.get("city", "")
    job_salary = (job.get("salary_min", 0), job.get("salary_max", 0))

    skill_score, matched, missing, extra = _calc_skill_score(job_skills, user_skills)
    edu_score = _calc_edu_score(job_edu, user_education)
    city_score = _calc_city_score(job_city, user_city)
    salary_score = _calc_salary_score(job_salary[0], job_salary[1], user_salary_expect)

    overall = round(
        skill_score * weights["skill"] +
        edu_score * weights["edu"] +
        city_score * weights["city"] +
        salary_score * weights["salary"],
        1
    )

    # 生成解释文本
    highlights, gaps = _build_explanation(
        int(overall), skill_score, edu_score, city_score, salary_score,
        job_city, matched, missing, user_city, job_edu, user_education,
    )
    summary = _build_summary(int(overall), skill_score, edu_score, city_score, salary_score)

    return MatchDetail(
        skill_score=skill_score,
        edu_score=edu_score,
        city_score=city_score,
        salary_score=salary_score,
        overall=overall,
        matched_skills=matched,
        missing_skills=missing,
        extra_skills=extra,
        summary=summary,
        highlights=highlights,
        gaps=gaps,
    )


def _build_explanation(
    overall: int,
    skill_score: float, edu_score: float, city_score: float, salary_score: float,
    job_city: str, matched: List[str], missing: List[str],
    user_city: Optional[str], job_edu: str, user_edu: Optional[str],
) -> Tuple[List[str], List[str]]:
    """生成亮点和差距说明"""
    highlights = []
    gaps = []

    # 技能亮点
    if skill_score >= 80:
        highlights.append(f"技能高度匹配 ({skill_score:.0f}%)，已掌握 {len(matched)}/{len(matched)+len(missing)} 项核心技能")
    elif skill_score >= 50:
        highlights.append(f"技能基本匹配 ({skill_score:.0f}%)，建议补充 {', '.join(missing[:2])}" if missing else "技能基本匹配")
    if matched:
        top_matched = matched[:3]
        if top_matched:
            highlights.append(f"核心匹配技能：{', '.join(top_matched)}")

    # 学历亮点
    if edu_score == 100:
        highlights.append("学历完全符合要求")
    elif edu_score >= 75:
        highlights.append("学历基本达标")

    # 城市亮点
    if city_score == 100:
        highlights.append(f"同城岗位 ({job_city})")
    elif city_score >= 50:
        highlights.append(f"城市相近 ({job_city})")

    # 薪资亮点
    if salary_score == 100:
        highlights.append("薪资范围与期望吻合")
    elif salary_score >= 70:
        highlights.append("薪资基本在可接受范围")

    # 缺失
    if missing:
        gaps.append(f"建议提升：{', '.join(missing[:3])}")
    if edu_score < 75:
        gaps.append(f"学历要求 {job_edu}，可通过项目经验弥补")
    if city_score < 50 and user_city:
        gaps.append(f"异地岗位，当前城市 {job_city}，需考虑通勤/搬迁")
    if salary_score < 60:
        gaps.append("薪资可能低于预期，建议沟通确认")

    return highlights[:4], gaps[:3]


def _build_summary(overall: int, skill: float, edu: float, city: float, salary: float) -> str:
    """根据综合分 + 各维度得分生成个性化总结"""
    # 找出短板和长板
    dims = {"技能": skill, "学历": edu, "城市": city, "薪资": salary}
    worst_dim = min(dims, key=dims.get)
    worst_val = dims[worst_dim]

    if overall >= 85:
        if worst_val >= 90:
            return "🏆 完美匹配！各项条件均高度契合"
        if worst_val >= 65:
            return f"🏆 强烈推荐！{worst_dim}可进一步了解"
        return f"🏆 强烈推荐！建议重点沟通{worst_dim}方面"
    elif overall >= 70:
        if worst_val < 50:
            return f"👍 推荐投递，{worst_dim}稍弱但整体良好"
        if skill >= 85:
            return "👍 技能突出，推荐投递"
        return "👍 推荐投递，综合条件良好"
    elif overall >= 55:
        if skill >= 80:
            return f"👀 技能过硬但{worst_dim}需沟通，可尝试"
        if worst_val < 40:
            return f"👀 {worst_dim}差距较大，可作备选"
        return f"👀 {worst_dim}稍弱，可做备选方案"
    else:
        if skill >= 60:
            return f"📌 技能尚可但{worst_dim}不理想，建议优先其他"
        if skill == 0:
            return f"📌 技能完全不匹配，建议积累相关技能后尝试"
        return f"📌 {worst_dim}差距较大，建议优先投递其他岗位"


def explain_batch(
    jobs: List[Dict],
    user_skills: List[str],
    user_education: Optional[str] = None,
    user_city: Optional[str] = None,
    user_salary_expect: Optional[int] = None,
) -> List[Dict]:
    """
    批量为岗位生成匹配解释，结果直接附加到每个 job 字典中。

    附加字段：
    - match_score (int):       综合匹配度 0-100
    - match_summary (str):     推荐评语
    - match_skill_score (float)
    - match_edu_score (float)
    - match_city_score (float)
    - match_salary_score (float)
    - match_skills (list):     已匹配技能
    - match_missing (list):    缺失技能
    - match_highlights (list): 推荐亮点
    - match_gaps (list):       待提升项
    """
    for job in jobs:
        detail = calculate_match(job, user_skills, user_education, user_city, user_salary_expect)
        job["match_score"] = int(detail.overall)
        job["match_summary"] = detail.summary
        job["match_skill_score"] = detail.skill_score
        job["match_edu_score"] = detail.edu_score
        job["match_city_score"] = detail.city_score
        job["match_salary_score"] = detail.salary_score
        job["match_skills"] = detail.matched_skills
        job["match_missing"] = detail.missing_skills
        job["match_highlights"] = detail.highlights
        job["match_gaps"] = detail.gaps

    logger.info(f"已为 {len(jobs)} 个岗位生成匹配解释")
    return jobs


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    from ranking.rule_rank import rule_rank
    from pipeline import recall_phase
    from mock_data import (
        get_mock_user_skills, get_mock_user_education, get_mock_user_city,
        get_mock_user_salary, get_mock_user_id,
        get_mock_jobs, get_mock_user_item_matrix,
    )
    from embedding import train_from_mock_data

    print("=" * 65)
    print("匹配度计算与解释生成模块测试")
    print("=" * 65)

    user_skills = get_mock_user_skills()
    user_edu = get_mock_user_education()
    user_city = get_mock_user_city()
    user_salary = get_mock_user_salary()
    jobs = get_mock_jobs(count=500)
    user_vec, job_vecs = train_from_mock_data()

    candidates, stats = recall_phase(
        user_skills, get_mock_user_id(), get_mock_user_item_matrix(), jobs,
        user_vec, job_vecs,
        user_education=user_edu, user_city=user_city, user_salary_expect=user_salary,
    )
    top20 = rule_rank(candidates, top_n=20)

    # 批量解释
    explained = explain_batch(top20, user_skills, user_edu, user_city, user_salary)

    print(f"\n用户: 技能={user_skills}, 学历={user_edu}, 城市={user_city}, 薪资={user_salary}K")
    print(f"\n{'='*65}")
    print(f"{'排名':<4} {'岗位':<18} {'匹配度':<6} {'技能':<4} {'学历':<4} {'城市':<4} {'薪资':<4} {'评语'}")
    print(f"{'='*65}")
    for rank, job in enumerate(explained, 1):
        print(f"{rank:<4} {job['title']:<18} "
              f"{job['match_skill_score']:<4.0f} {job['match_edu_score']:<4.0f} "
              f"{job['match_city_score']:<4.0f} {job['match_salary_score']:<4.0f} "
              f"{job['match_summary']}")

    print(f"\n--- 详细解释示例 (排名#1) ---")
    job1 = explained[0]
    print(f"岗位: {job1['title']} | {job1['company']} | {job1.get('city')}")
    print(f"匹配度: {job1['match_score']}%  评语: {job1['match_summary']}")
    print(f"  亮点: {job1['match_highlights']}")
    print(f"  差距: {job1['match_gaps']}")
    print(f"  匹配技能: {job1['match_skills']}")
    print(f"  缺失技能: {job1['match_missing']}")
