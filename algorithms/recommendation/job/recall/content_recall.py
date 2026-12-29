"""
内容召回：根据用户技能标签匹配岗位技能要求，计算技能重合度。

优化说明：
- 引入技能权重体系（不同技能对匹配的贡献不同）
- 增加学历匹配维度（用户学历与岗位要求的匹配度）
- 增加城市匹配（用户期望城市与岗位所在城市匹配）
- 增加薪资期望匹配（用户期望薪资与岗位薪资范围的匹配）
- 支持配置各个维度的权重

注意点：
- 学历不达标直接打0分，不按比例折算（企业极少降级录取）
- 城市不匹配不会完全否决，只是扣分（部分人可接受异地）
"""
from typing import List, Dict, Optional
from common import SKILL_WEIGHTS, EDUCATION_LEVELS


def content_recall(
    user_skills: List[str],
    jobs: List[Dict],
    user_education: Optional[str] = None,
    user_city: Optional[str] = None,
    user_salary_expect: Optional[int] = None,
    skill_weights: Optional[Dict[str, float]] = None,
    edu_weight: float = 0.15,
    city_weight: float = 0.10,
    salary_weight: float = 0.10,
) -> List[Dict]:
    """
    基于用户画像与岗位特征的多维度内容召回。

    综合得分 = skill_score * (1 - edu_weight - city_weight - salary_weight)
             + edu_score * edu_weight
             + city_score * city_weight
             + salary_score * salary_weight

    :param user_skills: 用户技能标签列表
    :param jobs: 岗位列表，每项含 id, title, required_skills, required_education, city, salary_min, salary_max
    :param user_education: 用户最高学历，如 "本科"
    :param user_city: 用户期望城市，如 "北京"
    :param user_salary_expect: 用户期望薪资（单位 K），如 20
    :param skill_weights: 技能权重字典
    :param edu_weight: 学历匹配权重（默认0.15）
    :param city_weight: 城市匹配权重（默认0.10）
    :param salary_weight: 薪资匹配权重（默认0.10）
    :return: 召回结果列表，按分数降序
    """
    if skill_weights is None:
        skill_weights = SKILL_WEIGHTS

    # 校验权重总和不超过1.0，避免分数溢出
    total_weight = edu_weight + city_weight + salary_weight
    if total_weight > 0.8:
        raise ValueError(f"内容召回各维度权重总和不能超过0.8（当前{total_weight}），"
                         f"需要给技能维度保留至少0.2的权重")

    scored_jobs = []
    user_skill_set = set(user_skills)

    # 冷启动保护：用户没有技能标签时，内容召回退化为基于学历/城市/薪资的匹配
    is_cold_start = len(user_skills) == 0

    for job in jobs:
        job_skills = job.get("required_skills", [])
        if not job_skills:
            continue

        # === 维度1：技能加权匹配度 ===
        if is_cold_start:
            skill_score = 0.5  # 冷启动时技能分给中间值，不拖后腿
        else:
            matched_weight = 0.0
            total_skill_weight = 0.0
            for skill in job_skills:
                w = skill_weights.get(skill, 0.8)
                total_skill_weight += w
                if skill in user_skill_set:
                    matched_weight += w

            skill_score = matched_weight / total_skill_weight if total_skill_weight > 0 else 0.0

        # === 维度2：学历匹配度（不达标直接0分） ===
        edu_score = 1.0
        if user_education and job.get("required_education"):
            user_edu_level = EDUCATION_LEVELS.get(user_education, 0)
            job_edu_level = EDUCATION_LEVELS.get(job["required_education"], 0)
            if user_edu_level >= job_edu_level and job_edu_level > 0:
                edu_score = 1.0
            elif user_edu_level > 0 and job_edu_level > 0:
                edu_score = 0.0  # 学历不达标，直接0分（企业极少降级录取）
            # 双方等级都=0的情况保留默认1.0

        # === 维度3：城市匹配度 ===
        city_score = 1.0
        if user_city and job.get("city"):
            city_score = 1.0 if user_city == job["city"] else 0.3
            # 城市不匹配给0.3（不是0，部分人可接受异地）

        # === 维度4：薪资匹配度 ===
        salary_score = 1.0
        if user_salary_expect is not None and job.get("salary_min") is not None and job.get("salary_max") is not None:
            s_min = job["salary_min"]
            s_max = job["salary_max"]
            if s_max >= user_salary_expect >= s_min:
                salary_score = 1.0  # 期望薪资在范围内，满分
            elif user_salary_expect < s_min:
                # 期望低于岗位最低→可能能力不够，扣分
                salary_score = max(0.3, user_salary_expect / s_min)
            else:
                # 期望高于岗位最高→可能超出预算，大幅扣分
                salary_score = max(0.1, s_max / user_salary_expect)

        # === 综合得分 ===
        skill_ratio = 1.0 - edu_weight - city_weight - salary_weight
        final_score = (
            skill_score * skill_ratio
            + edu_score * edu_weight
            + city_score * city_weight
            + salary_score * salary_weight
        )

        scored_jobs.append({
            **job,
            "recall_score": round(final_score, 4),
            "recall_type": "content",
            "detail": {
                "skill_score": round(skill_score, 4),
                "edu_score": round(edu_score, 4),
                "city_score": round(city_score, 4),
                "salary_score": round(salary_score, 4),
            },
        })

    scored_jobs.sort(key=lambda x: x["recall_score"], reverse=True)
    return scored_jobs
