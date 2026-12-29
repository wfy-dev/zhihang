from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timedelta
from typing import Any, Literal

from pydantic import BaseModel, Field

from .db import get_db_connection


CITY_KEYWORDS = [
    "贵阳",
    "贵安",
    "遵义",
    "六盘水",
    "安顺",
    "毕节",
    "铜仁",
    "北京",
    "上海",
    "深圳",
    "广州",
    "杭州",
    "成都",
    "重庆",
    "武汉",
    "南京",
    "苏州",
    "西安",
    "长沙",
]

ROLE_KEYWORDS = [
    "会计",
    "财务",
    "出纳",
    "审计",
    "税务",
    "文员",
    "助理",
    "后端",
    "Java",
    "Python",
    "前端",
    "测试",
    "运维",
    "数据分析",
    "算法",
    "产品经理",
    "运营",
    "行政",
    "人事",
    "销售",
    "客服",
    "市场",
    "设计",
    "教师",
    "叉车司机",
    "司机",
    "电工",
    "焊工",
    "普工",
    "质检",
    "仓管",
    "保育员",
    "家政",
    "面点师",
    "茶艺师",
    "美容师",
    "维修",
    "施工员",
]

SKILL_KEYWORDS = [
    "Java",
    "Python",
    "Go",
    "Vue",
    "React",
    "TypeScript",
    "JavaScript",
    "Spring",
    "Spring Boot",
    "MySQL",
    "PostgreSQL",
    "FastAPI",
    "Redis",
    "Docker",
    "Kubernetes",
    "Linux",
    "Excel",
    "Office",
    "办公软件",
    "SQL",
    "财务",
    "财务软件",
    "会计",
    "出纳",
    "审计",
    "税务",
    "凭证",
    "纳税申报",
    "数据分析",
    "自动化测试",
    "接口测试",
    "销售",
    "客服",
    "沟通",
    "沟通能力",
    "普通话",
    "行政",
    "电子商务",
    "叉车",
    "叉车司机证",
    "计算机等级",
    "保育员证",
    "家政服务员",
    "中式面点师",
    "西式面点师",
    "面点师",
    "茶艺师",
    "美容师",
    "汽车维修",
    "数控",
    "施工员证",
    "吃苦耐劳",
    "倒班",
]

CATEGORY_BY_ROLE = {
    "会计": "财务",
    "财务": "财务",
    "出纳": "财务",
    "审计": "财务",
    "后端": "后端开发",
    "Java": "后端开发",
    "Python": "后端开发",
    "前端": "前端开发",
    "测试": "测试",
    "运维": "运维",
    "数据分析": "数据分析",
    "算法": "算法",
    "产品经理": "产品",
    "运营": "运营",
    "行政": "行政",
    "文员": "行政",
    "助理": "行政",
    "人事": "人力资源",
    "销售": "销售",
    "客服": "客服",
    "市场": "市场",
    "设计": "设计",
    "司机": "物流",
    "叉车司机": "物流",
    "普工": "生产制造",
    "质检": "生产制造",
    "仓管": "物流",
    "保育员": "生活服务",
    "家政": "生活服务",
    "面点师": "餐饮服务",
    "茶艺师": "生活服务",
    "美容师": "生活服务",
    "维修": "技术服务",
    "施工员": "建筑业",
}

ROLE_CATEGORY_CODES = {
    "会计": set(),
    "财务": set(),
    "出纳": set(),
    "审计": set(),
    "税务": set(),
    "文员": set(),
    "助理": set(),
    "行政": set(),
    "人事": set(),
    "销售": {300, 500},
    "客服": {300},
    "运营": set(),
    "教师": {300},
    "保育员": {300},
    "家政": {300},
    "面点师": {300},
    "茶艺师": {300},
    "美容师": {300},
    "普工": {400},
    "质检": {400},
    "电工": {400},
    "焊工": {400},
    "维修": {400},
    "司机": {300, 400},
    "叉车司机": {400},
    "仓管": {300, 400},
    "施工员": {100},
}

SKILL_MATCH_ALIASES = {
    "Excel": ["Office", "办公软件", "计算机等级"],
    "Office": ["办公软件", "Excel", "计算机等级"],
    "办公软件": ["Office", "Excel", "计算机等级"],
    "财务": ["会计", "出纳", "审计", "税务", "纳税申报", "凭证", "财务软件"],
    "会计": ["财务", "出纳", "审计", "税务", "纳税申报", "凭证", "财务软件"],
    "税务": ["纳税申报", "财务", "会计"],
    "纳税申报": ["税务", "财务", "会计"],
    "客服": ["沟通", "沟通能力", "普通话"],
    "销售": ["沟通", "沟通能力", "普通话"],
    "行政": ["Office", "办公软件", "沟通", "普通话"],
    "沟通": ["沟通能力", "普通话"],
    "沟通能力": ["沟通", "普通话"],
    "普通话": ["沟通", "沟通能力"],
    "电子商务": ["电商", "运营", "沟通"],
    "叉车": ["叉车司机证", "N1"],
    "叉车司机证": ["叉车", "N1"],
    "施工员证": ["施工员", "建筑"],
    "保育员证": ["保育员"],
    "家政服务员": ["家政"],
    "中式面点师": ["面点师"],
    "西式面点师": ["面点师"],
    "汽车维修": ["维修"],
    "倒班": ["吃苦耐劳", "适应倒班"],
    "吃苦耐劳": ["适应倒班", "倒班"],
}

EDUCATION_RANKS = {
    "小学": 1,
    "小学及以下": 1,
    "初中": 2,
    "高中": 3,
    "高中/中职": 3,
    "中专": 3,
    "中职": 3,
    "大专": 4,
    "专科": 4,
    "本科": 5,
    "大学本科": 5,
    "硕士": 6,
    "硕士研究生": 6,
    "博士": 7,
    "博士研究生": 7,
}

EDUCATION_CODE_RANKS = {
    "1": 1,
    "2": 1,
    "3": 1,
    "4": 2,
    "5": 3,
    "6": 3,
    "7": 4,
    "8": 5,
    "9": 6,
    "10": 7,
    "11": 7,
    "14": 6,
    "21": 5,
    "31": 4,
    "41": 3,
    "44": 3,
    "47": 3,
    "61": 3,
    "71": 2,
    "81": 1,
}

DESIRE_SALARY_RANGES = {
    1: (0, 2000),
    2: (2000, 4000),
    3: (4000, 6000),
    4: (6000, 100000),
}


class EmploymentAgentIntent(BaseModel):
    raw_message: str = ""
    role_keywords: list[str] = Field(default_factory=list)
    city: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    commute_preference: bool = False
    parsed_skills: list[str] = Field(default_factory=list)


class EmploymentSkillProfile(BaseModel):
    source: str = "platform_profile"
    desired_job_title: str | None = None
    desired_city: str | None = None
    education: str | None = None
    skills: list[str] = Field(default_factory=list)
    salary_expectation_min: int | None = None
    salary_expectation_max: int | None = None
    public_tags: list[str] = Field(default_factory=list)
    service_notes: list[str] = Field(default_factory=list)


class EmploymentPolicyRecommendation(BaseModel):
    policy_id: int | None = None
    title: str
    target_group: str | None = None
    matched_reasons: list[str] = Field(default_factory=list)
    benefits: str | None = None
    apply_channel: str | None = None
    source_name: str | None = None
    source_url: str | None = None
    priority: int = 50


class EmploymentJobRecommendation(BaseModel):
    job_id: int
    title: str
    company_name: str | None = None
    category: str | None = None
    city: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    match_score: int = 0
    match_reasons: list[str] = Field(default_factory=list)
    gap_notes: list[str] = Field(default_factory=list)
    required_skills: list[str] = Field(default_factory=list)


class CareerActionItem(BaseModel):
    title: str
    description: str
    priority: Literal["high", "medium", "low"] = "medium"
    related_skills: list[str] = Field(default_factory=list)


class JobseekerAgentRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    history: list[dict[str, str]] = Field(default_factory=list)
    desired_job_title: str | None = Field(default=None, max_length=80)
    desired_city: str | None = Field(default=None, max_length=50)
    skills: list[str] = Field(default_factory=list)
    education: str | None = Field(default=None, max_length=50)
    salary_expectation_min: int | None = Field(default=None, ge=0)
    salary_expectation_max: int | None = Field(default=None, ge=0)
    top_n: int = Field(default=5, ge=1, le=20)


class ResumeDiagnosisReport(BaseModel):
    score: int
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]


class JobseekerAgentResponse(BaseModel):
    reply: str
    intent: EmploymentAgentIntent | None = None
    skill_profile: EmploymentSkillProfile | None = None
    recommended_jobs: list[EmploymentJobRecommendation] | None = None
    policies: list[EmploymentPolicyRecommendation] | None = None
    career_actions: list[CareerActionItem] | None = None
    data_sources: list[str] | None = None
    resume_diagnosis: ResumeDiagnosisReport | None = None
    suggested_interview_job: str | None = None


class StandardizedJobDraft(BaseModel):
    title: str = ""
    category: str | None = None
    description: str | None = None
    requirements: str | None = None
    salary_type: str = "month"
    salary_min: int | None = None
    salary_max: int | None = None
    city: str | None = None
    experience_required: str | None = None
    education_required: str | None = None
    status: str = "published"


class HrJobDraftRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1500)
    top_n: int = Field(default=8, ge=1, le=30)


class HrJobDraftResponse(BaseModel):
    reply: str
    draft: StandardizedJobDraft
    extracted_keywords: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0, ge=0, le=1)


class HrCandidateRecommendRequest(BaseModel):
    message: str | None = Field(default=None, max_length=1500)
    job_id: int | None = Field(default=None, ge=1)
    job_draft: StandardizedJobDraft | None = None
    top_n: int = Field(default=10, ge=1, le=30)


class CompanyProfileSummary(BaseModel):
    company_id: int | None = None
    company_name: str | None = None
    active_jobs: int = 0
    dominant_categories: list[str] = Field(default_factory=list)
    hiring_cities: list[str] = Field(default_factory=list)
    skill_demand: list[str] = Field(default_factory=list)
    recent_application_count: int = 0
    profile_summary: str = ""


class HrCandidateRecommendation(BaseModel):
    record_id: int
    data_source: str
    name: str
    id_card_masked: str | None = None
    education: str | None = None
    skills: str | None = None
    company: str | None = None
    employment_status: str | None = None
    match_score: int = 0
    match_reasons: list[str] = Field(default_factory=list)
    risk_notes: list[str] = Field(default_factory=list)
    policy_tags: list[str] = Field(default_factory=list)


class HrCandidateRecommendResponse(BaseModel):
    reply: str
    job_context: StandardizedJobDraft
    company_profile: CompanyProfileSummary
    candidates: list[HrCandidateRecommendation] = Field(default_factory=list)
    monitoring_summary: str
    data_sources: list[str] = Field(default_factory=list)


class CompanyDiagnosisReport(BaseModel):
    score: int
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]


class HrAgentChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1500)
    history: list[dict[str, str]] = Field(default_factory=list)


class HrAgentChatResponse(BaseModel):
    reply: str
    draft: StandardizedJobDraft | None = None
    candidates: list[HrCandidateRecommendation] | None = None
    company_diagnosis: CompanyDiagnosisReport | None = None


class EmploymentAgentAdminOverviewResponse(BaseModel):
    public_data_summary: dict[str, int] = Field(default_factory=dict)
    policy_rules: list[EmploymentPolicyRecommendation] = Field(default_factory=list)
    data_quality_notes: list[str] = Field(default_factory=list)
    intelligent_service_capabilities: list[str] = Field(default_factory=list)


def run_jobseeker_agent(payload: JobseekerAgentRequest, current_user: dict[str, Any]) -> JobseekerAgentResponse:
    user_id = int(current_user["user_id"])
    with get_db_connection() as conn:
        _seed_policy_rules_if_empty(conn)
        profile = _load_jobseeker_profile(conn, user_id)
        public_context = _load_claimed_public_context(conn, user_id)
        skill_profile = _build_skill_profile(payload, profile, public_context)
        intent = _parse_intent(payload.message, skill_profile)

    role_text = intent.role_keywords[0] if intent.role_keywords else skill_profile.desired_job_title or "当前意向"
    city_text = intent.city or skill_profile.desired_city or "合适城市"
    
    response_data = JobseekerAgentResponse(
        reply="正在思考...",
        intent=intent,
        skill_profile=skill_profile,
        data_sources=["平台简历/求职画像", *public_context.get("sources", [])]
    )

    try:
        from algorithms.agents.common.llm_factory import create_chat_model, LLMRuntimeConfig
        from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
        from langchain_core.tools import tool

        @tool
        def search_jobs_and_policies(job_title: str, city: str):
            """当用户明确提出寻找工作、找岗位、看机会时调用此工具。"""
            pass

        @tool
        def diagnose_resume(dummy: str = ""):
            """【重要】当用户要求诊断简历、评估自己能找什么工作、看简历短板时，必须立刻调用此工具！系统已内置用户的简历数据，无需让用户输入任何简历信息，直接调用即可。"""
            pass

        @tool
        def prepare_mock_interview(target_job_title: str):
            """当用户想练习面试、模拟面试、提升面试技巧时调用此工具。"""
            pass

        llm = create_chat_model(LLMRuntimeConfig.from_env())
        system_prompt = f"""你是一个专业、热情且懂人情世故的智能就业服务助手 (Career Navigator Agent)。
【核心规则】：
1. 只有当用户明确表示想“找工作、看机会、寻找政策、推荐岗位”时，才调用 search_jobs_and_policies 工具。
2. 【最高优先级】只要用户提到“诊断简历”、“打分”、“评估简历”、“我的短板”，你必须立刻直接调用 diagnose_resume 工具！绝对禁止向用户索要简历内容，因为系统已经连接了数据库。
3. 只有当用户明确要求“练习面试、模拟面试”时，才调用 prepare_mock_interview 工具。
4. 【极度重要】如果用户只是打招呼（如“你好”、“在吗”）、闲聊、或咨询通用职场建议，绝对不要调用任何工具！必须直接用纯文本回复用户！
5. 再次强调：系统底层已直接对接用户的档案数据库。任何时候都不要说“我没有看到你的简历”、“请发给我你的简历”，直接调用工具即可。

用户的已知技能: {', '.join(skill_profile.skills) if skill_profile.skills else '无'}
用户的默认意向岗位: {role_text}
用户的默认城市: {city_text}
"""
        messages = [SystemMessage(content=system_prompt)]
        for msg in payload.history[-8:]:
            content = msg.get("content", "")
            if msg.get("role") == "user":
                messages.append(HumanMessage(content=content))
            else:
                messages.append(AIMessage(content=content))
        messages.append(HumanMessage(content=payload.message))

        llm_with_tools = llm.bind_tools([search_jobs_and_policies, diagnose_resume, prepare_mock_interview])
        ai_msg = llm_with_tools.invoke(messages)
        messages.append(ai_msg)

        if ai_msg.tool_calls:
            tool_call = ai_msg.tool_calls[0]
            action = tool_call["name"]
            args = tool_call["args"]

            if action == "search_jobs_and_policies":
                with get_db_connection() as conn:
                    jobs = _recommend_jobs_for_jobseeker(conn, intent, skill_profile, payload.top_n)
                    policies = _recommend_policies(conn, skill_profile.public_tags, payload.message, limit=4)
                response_data.recommended_jobs = jobs
                response_data.policies = policies
                response_data.career_actions = _build_career_actions(jobs, policies, skill_profile)
                tool_msg_content = f"成功检索到 {len(jobs)} 个岗位和 {len(policies)} 条政策。告诉用户并展示卡片（不用罗列详情）。"
            
            elif action == "diagnose_resume":
                import json
                resume_json = json.dumps(profile.get("resume", {}), ensure_ascii=False) if profile.get("resume") else "（无详细简历，仅有部分标签信息）"
                diag_prompt = f"""请扮演专业的资深HR，根据以下用户的求职信息，对其进行“简历与职业竞争力诊断”。
目标岗位：{role_text}
掌握技能：{', '.join(skill_profile.skills) if skill_profile.skills else '无'}

完整的简历解析数据如下：
{resume_json}

请结合上面的简历内容（如学历、工作经历、项目经历等），给出专业真实的诊断。
请必须仅返回一个合法的JSON对象（不要包含markdown代码块符号如```json），格式如下：
{{
  "score": 85,
  "strengths": ["优势1", "优势2"],
  "weaknesses": ["短板1"],
  "suggestions": ["建议1"]
}}
"""
                try:
                    diag_res = llm.invoke([HumanMessage(content=diag_prompt)])
                    # Extract JSON from output
                    text = diag_res.content.strip()
                    if text.startswith("```json"):
                        text = text[7:]
                    if text.startswith("```"):
                        text = text[3:]
                    if text.endswith("```"):
                        text = text[:-3]
                    text = text.strip()
                    parsed = json.loads(text)
                    diagnosis_result = ResumeDiagnosisReport(
                        score=parsed.get("score", 80),
                        strengths=parsed.get("strengths", []),
                        weaknesses=parsed.get("weaknesses", []),
                        suggestions=parsed.get("suggestions", [])
                    )
                    response_data.resume_diagnosis = diagnosis_result
                    tool_msg_content = f"已生成简历诊断，评分为 {diagnosis_result.score}。请告诉用户诊断结果卡片已生成。"
                except Exception as e:
                    import logging
                    logging.getLogger(__name__).error(f"Diagnose resume json parse failed: {e}, text: {diag_res.content}")
                    diagnosis_result = ResumeDiagnosisReport(score=80, strengths=["具备一定基础"], weaknesses=["具体信息较少"], suggestions=["建议补充项目经验"])
                    response_data.resume_diagnosis = diagnosis_result
                    tool_msg_content = "生成简历诊断异常，已使用默认诊断卡片兜底。告诉用户生成成功。"

            elif action == "prepare_mock_interview":
                j_title = args.get("target_job_title", role_text)
                response_data.suggested_interview_job = j_title
                tool_msg_content = f"已成功准备好 {j_title} 的模拟面试入口。提示用户点击下方卡片开启面试。"

            else:
                tool_msg_content = "工具调用失败，未知工具。"
            
            messages.append(ToolMessage(tool_call_id=tool_call["id"], content=tool_msg_content, name=action))
            final_response = llm.invoke(messages)
            response_data.reply = str(final_response.content)
        else:
            response_data.reply = str(ai_msg.content)

    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Agent tool execution failed: {e}", exc_info=True)
        with get_db_connection() as conn:
            jobs = _recommend_jobs_for_jobseeker(conn, intent, skill_profile, payload.top_n)
            policies = _recommend_policies(conn, skill_profile.public_tags, payload.message, limit=4)
        response_data.recommended_jobs = jobs
        response_data.policies = policies
        response_data.reply = f"我已按“{role_text} / {city_text}”理解你的需求，先筛出了 {len(jobs)} 个岗位。（系统异常，回退至基础模式：{str(e)}）"

    return response_data


def build_hr_job_draft(payload: HrJobDraftRequest, current_user: dict[str, Any]) -> HrJobDraftResponse:
    draft, keywords, missing_fields, confidence = _draft_job_from_text(payload.message)
    reply = "已把自然语言岗位需求整理为标准化发布信息。"
    if missing_fields:
        reply += " 建议补充：" + "、".join(missing_fields) + "。"
    return HrJobDraftResponse(
        reply=reply,
        draft=draft,
        extracted_keywords=keywords,
        missing_fields=missing_fields,
        confidence=confidence,
    )


def recommend_hr_candidates(
    payload: HrCandidateRecommendRequest,
    current_user: dict[str, Any],
) -> HrCandidateRecommendResponse:
    with get_db_connection() as conn:
        _seed_policy_rules_if_empty(conn)
        job_context = _resolve_hr_job_context(conn, payload)
        company_profile = _load_company_profile(conn, current_user)
        candidates = _recommend_candidates(conn, job_context, payload.top_n)
        recent_count = _count_recent_public_records(conn)

    reply = f"已基于岗位“{job_context.title or '未命名岗位'}”从公共就业人才库中筛选 {len(candidates)} 位候选人，并生成匹配理由。"
    monitoring_summary = f"近 30 天公共就业库新增/更新 {recent_count} 条记录，可用于持续监测和主动推送。"
    return HrCandidateRecommendResponse(
        reply=reply,
        job_context=job_context,
        company_profile=company_profile,
        candidates=candidates,
        monitoring_summary=monitoring_summary,
        data_sources=["employment_record_1", "employment_record_2", "企业岗位表", "平台投递表"],
    )


def get_hr_company_profile(current_user: dict[str, Any]) -> CompanyProfileSummary:
    with get_db_connection() as conn:
        return _load_company_profile(conn, current_user)


def get_admin_agent_overview() -> EmploymentAgentAdminOverviewResponse:
    with get_db_connection() as conn:
        _seed_policy_rules_if_empty(conn)
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM employment_record_1")
            record1_total = int(cur.fetchone()["total"] or 0)
            cur.execute("SELECT COUNT(*) AS total FROM employment_record_2")
            record2_total = int(cur.fetchone()["total"] or 0)
            cur.execute("SELECT COUNT(*) AS total FROM employment_policy_rules WHERE enabled = TRUE")
            policy_total = int(cur.fetchone()["total"] or 0)
            cur.execute("SELECT COUNT(*) AS total FROM data_claim_record WHERE status = 'approved'")
            approved_claims = int(cur.fetchone()["total"] or 0)
            cur.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN idcard_number IS NULL OR idcard_number = '' THEN 1 ELSE 0 END), 0) AS missing_idcard,
                    COALESCE(SUM(CASE WHEN phone IS NULL OR phone = '' THEN 1 ELSE 0 END), 0) AS missing_phone
                FROM employment_record_1
                """
            )
            quality1 = cur.fetchone()
            cur.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN id_card IS NULL OR id_card = '' THEN 1 ELSE 0 END), 0) AS missing_idcard,
                    COALESCE(SUM(CASE WHEN special_skill IS NULL OR special_skill = '' THEN 1 ELSE 0 END), 0) AS missing_skill
                FROM employment_record_2
                """
            )
            quality2 = cur.fetchone()
        policies = _recommend_policies(conn, ["college_graduate", "registered_unemployed", "training_willing"], "", limit=10)

    notes = [
        f"Record1 缺失身份证 {int(quality1['missing_idcard'] or 0)} 条，缺失手机号 {int(quality1['missing_phone'] or 0)} 条。",
        f"Record2 缺失身份证 {int(quality2['missing_idcard'] or 0)} 条，缺失技能 {int(quality2['missing_skill'] or 0)} 条。",
        "当前政策库为本地规则种子，后续可接入人社部门公开政策文件和办理链接。",
    ]
    return EmploymentAgentAdminOverviewResponse(
        public_data_summary={
            "record1_total": record1_total,
            "record2_total": record2_total,
            "enabled_policy_rules": policy_total,
            "approved_claims": approved_claims,
        },
        policy_rules=policies,
        data_quality_notes=notes,
        intelligent_service_capabilities=[
            "求职者自然语言意图识别",
            "岗位智能匹配与解释",
            "就业政策精准推送",
            "企业岗位对话式标准化发布",
            "公共人才库候选人主动推荐",
            "企业用工画像与招聘数据分析",
        ],
    )


def _parse_intent(message: str, profile: EmploymentSkillProfile) -> EmploymentAgentIntent:
    role_keywords = _extract_keywords(message, ROLE_KEYWORDS)
    parsed_skills = _extract_keywords(message, SKILL_KEYWORDS)
    city = _extract_city(message) or profile.desired_city
    salary_min, salary_max = _extract_salary_range(message)
    commute_preference = any(word in message for word in ["离家近", "附近", "通勤", "近一点", "本地"])
    if commute_preference and not city:
        city = profile.desired_city
    if not role_keywords and profile.desired_job_title:
        role_keywords = _extract_keywords(profile.desired_job_title, ROLE_KEYWORDS) or [profile.desired_job_title]
    return EmploymentAgentIntent(
        raw_message=message,
        role_keywords=role_keywords,
        city=city,
        salary_min=salary_min or profile.salary_expectation_min,
        salary_max=salary_max or profile.salary_expectation_max,
        commute_preference=commute_preference,
        parsed_skills=parsed_skills,
    )


def _load_jobseeker_profile(conn: Any, user_id: int) -> dict[str, Any]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT real_name, current_status, desired_job_title, desired_city,
                   salary_expectation_min, salary_expectation_max
            FROM job_seeker_profiles
            WHERE user_id = %s
            LIMIT 1
            """,
            (user_id,),
        )
        profile_row = cur.fetchone() or {}
        cur.execute(
            """
            SELECT parsed_data
            FROM resumes
            WHERE user_id = %s AND deleted_at IS NULL
            ORDER BY is_default DESC, updated_at DESC
            LIMIT 1
            """,
            (user_id,),
        )
        resume_row = cur.fetchone() or {}
    parsed_data = resume_row.get("parsed_data") or {}
    if isinstance(parsed_data, str):
        try:
            parsed_data = json.loads(parsed_data)
        except json.JSONDecodeError:
            parsed_data = {}
    return {"profile": profile_row, "resume": parsed_data if isinstance(parsed_data, dict) else {}}


def _load_claimed_public_context(conn: Any, user_id: int) -> dict[str, Any]:
    context: dict[str, Any] = {"record1": None, "record2": None, "sources": [], "tags": [], "notes": []}
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT data_source, external_record_id
            FROM data_claim_record
            WHERE user_id = %s AND status = 'approved'
            ORDER BY reviewed_at DESC NULLS LAST, created_at DESC
            LIMIT 5
            """,
            (user_id,),
        )
        claims = cur.fetchall()
        for claim in claims:
            data_source = str(claim["data_source"])
            external_id = int(claim["external_record_id"])
            if data_source == "record1" and not context["record1"]:
                cur.execute("SELECT * FROM employment_record_1 WHERE id = %s LIMIT 1", (external_id,))
                context["record1"] = cur.fetchone()
                context["sources"].append("公共就业基础台账")
            if data_source == "record2" and not context["record2"]:
                cur.execute("SELECT * FROM employment_record_2 WHERE id = %s LIMIT 1", (external_id,))
                context["record2"] = cur.fetchone()
                context["sources"].append("公共就业详细服务台账")
    context["tags"] = _public_tags_from_records(context.get("record1"), context.get("record2"))
    return context


def _build_skill_profile(
    payload: JobseekerAgentRequest,
    profile_context: dict[str, Any],
    public_context: dict[str, Any],
) -> EmploymentSkillProfile:
    profile = profile_context.get("profile") or {}
    resume = profile_context.get("resume") or {}
    resume_skills = resume.get("skills") if isinstance(resume.get("skills"), list) else []
    education = payload.education or _first_education(resume) or _education_from_public(public_context)
    skills = _dedupe([*payload.skills, *[str(skill) for skill in resume_skills], *_skills_from_public(public_context)])
    desired_job_title = payload.desired_job_title or profile.get("desired_job_title") or resume.get("target_role")
    desired_city = payload.desired_city or profile.get("desired_city") or resume.get("city")
    tags = _dedupe([*public_context.get("tags", []), *_tags_from_profile(profile, payload.message)])
    return EmploymentSkillProfile(
        source="platform_profile+public_data" if public_context.get("sources") else "platform_profile",
        desired_job_title=desired_job_title,
        desired_city=desired_city,
        education=education,
        skills=skills,
        salary_expectation_min=payload.salary_expectation_min or profile.get("salary_expectation_min"),
        salary_expectation_max=payload.salary_expectation_max or profile.get("salary_expectation_max"),
        public_tags=tags,
        service_notes=public_context.get("notes", []),
    )


def _recommend_jobs_for_jobseeker(
    conn: Any,
    intent: EmploymentAgentIntent,
    profile: EmploymentSkillProfile,
    top_n: int,
) -> list[EmploymentJobRecommendation]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT j.job_id, j.title, j.category, j.description, j.requirements,
                   j.salary_min, j.salary_max, j.city, c.name AS company_name
            FROM jobs j
            LEFT JOIN companies c ON c.company_id = j.company_id
            WHERE j.deleted_at IS NULL AND j.status = 'published'
            ORDER BY COALESCE(j.publish_time, j.created_at) DESC
            LIMIT 200
            """
        )
        rows = cur.fetchall()
    scored = [_score_job(row, intent, profile) for row in rows]
    scored.sort(key=lambda item: item.match_score, reverse=True)
    return scored[:top_n]


def _score_job(row: dict[str, Any], intent: EmploymentAgentIntent, profile: EmploymentSkillProfile) -> EmploymentJobRecommendation:
    full_text = " ".join(
        str(row.get(key) or "") for key in ("title", "category", "description", "requirements")
    )
    job_skills = _extract_keywords(full_text, SKILL_KEYWORDS)
    role_hits = [role for role in intent.role_keywords if role.lower() in full_text.lower()]
    user_skills = _dedupe([*profile.skills, *intent.parsed_skills])
    skill_hits = [skill for skill in user_skills if skill.lower() in full_text.lower()]
    score = 25
    reasons: list[str] = []
    gaps: list[str] = []

    if role_hits:
        score += 28
        reasons.append("岗位名称/描述命中求职意向：" + "、".join(role_hits[:3]))
    elif intent.role_keywords:
        gaps.append("岗位方向与表达的求职意向不是完全一致")

    if job_skills:
        overlap_ratio = len(skill_hits) / max(len(job_skills), 1)
        score += int(min(32, 32 * overlap_ratio + len(skill_hits) * 4))
        if skill_hits:
            reasons.append("技能匹配：" + "、".join(skill_hits[:5]))
        missing = [skill for skill in job_skills if skill not in skill_hits]
        if missing:
            gaps.append("可补强技能：" + "、".join(missing[:4]))
    elif user_skills:
        score += 8

    if intent.city and row.get("city"):
        if str(row["city"]) == intent.city:
            score += 18
            reasons.append("工作城市符合预期")
        else:
            gaps.append(f"城市为{row['city']}，与期望{intent.city}不同")
    elif row.get("city"):
        score += 5

    if _salary_overlaps(intent.salary_min, intent.salary_max, row.get("salary_min"), row.get("salary_max")):
        score += 12
        reasons.append("薪资区间与期望有交集")
    elif intent.salary_min or intent.salary_max:
        gaps.append("薪资区间可能需要进一步沟通")

    score = max(0, min(score, 98))
    if not reasons:
        reasons.append("岗位处于发布状态，可作为备选机会")
    return EmploymentJobRecommendation(
        job_id=int(row["job_id"]),
        title=str(row.get("title") or ""),
        company_name=row.get("company_name"),
        category=row.get("category"),
        city=row.get("city"),
        salary_min=row.get("salary_min"),
        salary_max=row.get("salary_max"),
        match_score=score,
        match_reasons=reasons,
        gap_notes=gaps[:3],
        required_skills=job_skills,
    )


def _draft_job_from_text(message: str) -> tuple[StandardizedJobDraft, list[str], list[str], float]:
    roles = _extract_keywords(message, ROLE_KEYWORDS)
    skills = _extract_keywords(message, SKILL_KEYWORDS)
    city = _extract_city(message)
    salary_min, salary_max = _extract_salary_range(message)
    education = _extract_education(message)
    experience = _extract_experience(message)
    title = _build_title_from_roles(roles, message)
    category = CATEGORY_BY_ROLE.get(roles[0]) if roles else None
    requirement_lines = []
    if education:
        requirement_lines.append(f"学历要求：{education}")
    if experience:
        requirement_lines.append(f"经验要求：{experience}")
    if skills:
        requirement_lines.append("技能要求：" + "、".join(skills))
    if "沟通" in message or "协作" in message:
        requirement_lines.append("综合素质：具备良好的沟通协作能力")
    missing = []
    if not title:
        missing.append("岗位名称")
    if not city:
        missing.append("工作城市")
    if not salary_min and not salary_max:
        missing.append("薪资范围")
    if not education:
        missing.append("学历要求")
    confidence = 1 - len(missing) * 0.16
    draft = StandardizedJobDraft(
        title=title or "待补充岗位名称",
        category=category,
        description=message.strip(),
        requirements="\n".join(requirement_lines) if requirement_lines else None,
        salary_min=salary_min,
        salary_max=salary_max,
        city=city,
        experience_required=experience,
        education_required=education,
        status="published",
    )
    return draft, _dedupe([*roles, *skills]), missing, max(0.25, round(confidence, 2))


def _resolve_hr_job_context(conn: Any, payload: HrCandidateRecommendRequest) -> StandardizedJobDraft:
    if payload.job_draft:
        return payload.job_draft
    if payload.job_id:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT title, category, description, requirements, salary_type, salary_min, salary_max,
                       city, experience_required, education_required, status
                FROM jobs
                WHERE job_id = %s AND deleted_at IS NULL
                LIMIT 1
                """,
                (payload.job_id,),
            )
            row = cur.fetchone()
        if row:
            return StandardizedJobDraft(**{key: row.get(key) for key in StandardizedJobDraft.model_fields})
    draft, _, _, _ = _draft_job_from_text(payload.message or "")
    return draft


def _load_company_profile(conn: Any, current_user: dict[str, Any]) -> CompanyProfileSummary:
    user_id = int(current_user["user_id"])
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT c.company_id, c.name
            FROM hr_profiles hp
            JOIN companies c ON c.company_id = hp.company_id
            WHERE hp.user_id = %s
            LIMIT 1
            """,
            (user_id,),
        )
        company = cur.fetchone()
        company_id = int(company["company_id"]) if company else None
        company_name = company.get("name") if company else None
        where = "j.company_id = %s" if company_id else "j.created_by = %s"
        param = company_id or user_id
        cur.execute(
            f"""
            SELECT j.category, j.city, j.requirements, j.description, j.title
            FROM jobs j
            WHERE j.deleted_at IS NULL AND {where}
            ORDER BY j.updated_at DESC
            LIMIT 200
            """,
            (param,),
        )
        jobs = cur.fetchall()
        cur.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM applications a
            JOIN jobs j ON j.job_id = a.job_id
            WHERE a.deleted_at IS NULL AND a.applied_time >= %s AND {where}
            """,
            (datetime.now() - timedelta(days=30), param),
        )
        recent_application_count = int(cur.fetchone()["total"] or 0)
    categories = [str(row.get("category")) for row in jobs if row.get("category")]
    cities = [str(row.get("city")) for row in jobs if row.get("city")]
    skill_counter: Counter[str] = Counter()
    for row in jobs:
        skill_counter.update(_extract_keywords(" ".join(str(row.get(k) or "") for k in ("title", "requirements", "description")), SKILL_KEYWORDS))
    top_categories = [item for item, _ in Counter(categories).most_common(4)]
    top_cities = [item for item, _ in Counter(cities).most_common(4)]
    top_skills = [item for item, _ in skill_counter.most_common(6)]
    summary = f"当前企业近似画像：{len(jobs)} 个在库岗位，主要招聘方向为{_join_or_default(top_categories, '暂无明显方向')}，重点城市为{_join_or_default(top_cities, '未集中')}。"
    return CompanyProfileSummary(
        company_id=company_id,
        company_name=company_name,
        active_jobs=len(jobs),
        dominant_categories=top_categories,
        hiring_cities=top_cities,
        skill_demand=top_skills,
        recent_application_count=recent_application_count,
        profile_summary=summary,
    )


def _recommend_candidates(conn: Any, job: StandardizedJobDraft, top_n: int) -> list[HrCandidateRecommendation]:
    job_text = " ".join(str(value or "") for value in [job.title, job.category, job.description, job.requirements])
    job_skills = _extract_keywords(job_text, SKILL_KEYWORDS)
    role_keywords = _extract_keywords(job_text, ROLE_KEYWORDS)
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, name, id_card, edu_degree, special_skill, obt_empt_company, obt_empt_status,
                   colleges_is, urban_hard_obt_empt_is, djsy_is, insure_is, insitutions_accepted,
                   desire_category, desire_job_type, desire_salary, created_at
            FROM employment_record_2
            ORDER BY created_at DESC
            LIMIT 10000
            """
        )
        record2_rows = cur.fetchall()
        cur.execute(
            """
            SELECT id, name, idcard_number, education_degree, employment_company_name, employed_flag,
                   willingness_to_train_flag, updated_at
            FROM employment_record_1
            ORDER BY updated_at DESC NULLS LAST, created_at DESC
            LIMIT 500
            """
        )
        record1_rows = cur.fetchall()
    candidates: list[HrCandidateRecommendation] = []
    for row in record2_rows:
        candidates.append(_score_record2_candidate(row, job, job_skills, role_keywords))
    for row in record1_rows:
        candidates.append(_score_record1_candidate(row, job, role_keywords))
    candidates.sort(key=lambda item: item.match_score, reverse=True)
    return candidates[:top_n]



def run_hr_agent_chat(payload: HrAgentChatRequest, current_user: dict[str, Any]) -> HrAgentChatResponse:
    user_id = int(current_user["user_id"])
    response_data = HrAgentChatResponse(reply="正在思考...")

    try:
        from algorithms.agents.common.llm_factory import create_chat_model, LLMRuntimeConfig
        from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
        from langchain_core.tools import tool

        with get_db_connection() as conn:
            company_profile = _load_company_profile(conn, current_user)

        @tool
        def draft_job(requirements: str):
            """当HR给出招人需求、要求撰写岗位要求时调用。传入原始的招人需求字符串。"""
            pass

        @tool
        def search_talents(job_title: str):
            """当HR要求捞取候选人、寻找人才、推荐人才时调用。"""
            pass

        @tool
        def diagnose_company_hiring():
            """当HR要求诊断企业招聘竞争力、分析招聘效果时调用。"""
            pass

        llm = create_chat_model(LLMRuntimeConfig.from_env())
        system_prompt = f"""你是一个专业、资深的招聘服务智能助手 (HR Recruitment Agent)。
【核心规则】：
1. 只有当HR明确要求“发布岗位、写招人需求、起草JD”时，才调用 draft_job 工具。
2. 只有当HR明确要求“找人才、推荐候选人、捕鱼”时，才调用 search_talents 工具。
3. 只有当HR明确要求“诊断招聘竞争力、分析招聘效果”时，才调用 diagnose_company_hiring 工具。
4. 【极度重要】如果HR只是打招呼、闲聊、或咨询通用HR管理问题（如“最近招人难怎么办”、“劳动法纠纷”），绝对不要调用任何工具，必须直接用纯文本回复！

【企业上下文】
- 企业名称: {company_profile.company_name or '未知'}
- 在库岗位数: {company_profile.active_jobs}
- 近期投递数: {company_profile.recent_application_count}
- 核心用工需求: {', '.join(company_profile.skill_demand) if company_profile.skill_demand else '未设置'}
"""
        messages = [SystemMessage(content=system_prompt)]
        for msg in payload.history[-8:]:
            content = msg.get("content", "")
            if msg.get("role") == "user":
                messages.append(HumanMessage(content=content))
            else:
                messages.append(AIMessage(content=content))
        messages.append(HumanMessage(content=payload.message))

        llm_with_tools = llm.bind_tools([draft_job, search_talents, diagnose_company_hiring])
        ai_msg = llm_with_tools.invoke(messages)
        messages.append(ai_msg)

        if ai_msg.tool_calls:
            tool_call = ai_msg.tool_calls[0]
            action = tool_call["name"]
            args = tool_call["args"]

            if action == "draft_job":
                reqs = args.get("requirements", payload.message)
                draft, keywords, missing, conf = _draft_job_from_text(reqs)
                response_data.draft = draft
                tool_msg_content = f"已成功生成岗位草稿，包含字段 {draft.title} 等。请告知HR表单已在界面展示。"

            elif action == "search_talents":
                job_title = args.get("job_title", "通用岗位")
                job_context = StandardizedJobDraft(title=job_title)
                with get_db_connection() as conn:
                    candidates = _recommend_candidates(conn, job_context, top_n=5)
                response_data.candidates = candidates
                tool_msg_content = f"已成功从人才库中匹配到 {len(candidates)} 位相关候选人。请告知HR人才卡片已展示。"

            elif action == "diagnose_company_hiring":
                import json as _json
                diag_prompt = f"""请扮演资深人力资源专家，根据以下企业招聘数据进行诊断。
企业名：{company_profile.company_name}
在库岗位数：{company_profile.active_jobs}
近30日投递数：{company_profile.recent_application_count}
核心技能需求：{', '.join(company_profile.skill_demand) if company_profile.skill_demand else '未设置'}

请必须仅返回一个合法的JSON对象（不要包含markdown代码块符号如```json），格式如下：
{{
  "score": 75,
  "strengths": ["优势1"],
  "weaknesses": ["劣势1"],
  "suggestions": ["建议1"]
}}
"""
                try:
                    diag_res = llm.invoke([HumanMessage(content=diag_prompt)])
                    text = diag_res.content.strip()
                    if text.startswith("```json"):
                        text = text[7:]
                    if text.startswith("```"):
                        text = text[3:]
                    if text.endswith("```"):
                        text = text[:-3]
                    text = text.strip()
                    parsed = _json.loads(text)
                    diagnosis_result = CompanyDiagnosisReport(
                        score=parsed.get("score", 70),
                        strengths=parsed.get("strengths", []),
                        weaknesses=parsed.get("weaknesses", []),
                        suggestions=parsed.get("suggestions", [])
                    )
                    response_data.company_diagnosis = diagnosis_result
                    tool_msg_content = f"已生成企业诊断报告，评分为 {diagnosis_result.score}。请告知HR诊断报告已生成。"
                except Exception as diag_e:
                    import logging
                    logging.getLogger(__name__).error(f"HR diagnose JSON parse failed: {diag_e}")
                    diagnosis_result = CompanyDiagnosisReport(score=70, strengths=["具备基础招聘体系"], weaknesses=["数据不足"], suggestions=["建议完善岗位信息"])
                    response_data.company_diagnosis = diagnosis_result
                    tool_msg_content = "已生成默认诊断报告。告知HR报告已生成。"

            else:
                tool_msg_content = "未知的工具调用。"
            
            messages.append(ToolMessage(tool_call_id=tool_call["id"], content=tool_msg_content, name=action))
            final_response = llm.invoke(messages)
            response_data.reply = str(final_response.content)
        else:
            response_data.reply = str(ai_msg.content)

    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"HR Agent tool execution failed: {e}", exc_info=True)
        response_data.reply = "抱歉，我在思考时遇到了一点网络波动，暂时无法完成操作。（大模型调用异常）"

    return response_data


def _score_record2_candidate(
    row: dict[str, Any],
    job: StandardizedJobDraft,
    job_skills: list[str],
    role_keywords: list[str],
) -> HrCandidateRecommendation:
    text = " ".join(str(row.get(key) or "") for key in ("special_skill", "edu_degree", "obt_empt_company"))
    skill_hits = _semantic_skill_hits(job_skills, text)
    role_hits = _semantic_role_hits(role_keywords, text, row, skill_hits)
    score = 24
    reasons: list[str] = []
    risk_notes: list[str] = []
    tags = _tags_from_record2(row)
    if skill_hits:
        score += min(30, 10 + len(skill_hits) * 7)
        reasons.append("技能命中：" + "、".join(skill_hits[:5]))
    if role_hits:
        score += 12
        reasons.append("经历、技能或求职意向命中岗位方向：" + "、".join(role_hits[:3]))
    if _education_meets(row.get("edu_degree"), job.education_required):
        score += 6
        reasons.append("学历条件满足岗位要求")
    elif job.education_required and row.get("edu_degree"):
        risk_notes.append(f"学历为{row.get('edu_degree')}，需确认是否满足{job.education_required}要求")
    if _desire_salary_matches_job(row.get("desire_salary"), job.salary_min, job.salary_max):
        score += 4
        reasons.append("期望薪资档位与岗位薪资匹配")
    if str(row.get("obt_empt_status")) != "1":
        score += 10
        reasons.append("当前未稳定就业，可优先触达")
    else:
        risk_notes.append("公共台账显示已就业，建议先确认求职意愿")
    if "college_graduate" in tags:
        score += 3
        reasons.append("高校毕业生群体，适合校招/初中级岗位")
    if not row.get("special_skill") or "无特殊技能" in str(row.get("special_skill")):
        risk_notes.append("技能字段缺失，需二次沟通补充简历")
    return HrCandidateRecommendation(
        record_id=int(row["id"]),
        data_source="record2",
        name=str(row.get("name") or ""),
        id_card_masked=_mask_id_card(row.get("id_card")),
        education=row.get("edu_degree"),
        skills=row.get("special_skill"),
        company=row.get("obt_empt_company"),
        employment_status="已就业" if str(row.get("obt_empt_status")) == "1" else "未就业/待确认",
        match_score=max(0, min(score, 98)),
        match_reasons=reasons or ["公共详细服务台账中具备可触达记录"],
        risk_notes=risk_notes,
        policy_tags=tags,
    )


def _score_record1_candidate(
    row: dict[str, Any],
    job: StandardizedJobDraft,
    role_keywords: list[str],
) -> HrCandidateRecommendation:
    score = 28
    reasons = ["来自基础就业台账，可补充作为泛匹配候选"]
    risk_notes = ["基础台账缺少技能字段，推荐前需补充技能画像"]
    if str(row.get("employed_flag")) == "2":
        score += 18
        reasons.append("当前未就业，触达优先级较高")
    if str(row.get("willingness_to_train_flag")) == "1":
        score += 8
        reasons.append("具备培训意愿，可与岗前培训联动")
    if _education_meets(row.get("education_degree"), job.education_required):
        score += 4
        reasons.append("学历条件初步满足岗位要求")
    if role_keywords and row.get("employment_company_name"):
        role_hits = [role for role in role_keywords if role.lower() in str(row.get("employment_company_name")).lower()]
        if role_hits:
            score += 6
            reasons.append("历史就业单位文本命中岗位方向：" + "、".join(role_hits[:2]))
    return HrCandidateRecommendation(
        record_id=int(row["id"]),
        data_source="record1",
        name=str(row.get("name") or ""),
        id_card_masked=_mask_id_card(row.get("idcard_number")),
        education=row.get("education_degree"),
        skills=None,
        company=row.get("employment_company_name"),
        employment_status="已就业" if str(row.get("employed_flag")) == "1" else "未就业/待确认",
        match_score=min(score, 72),
        match_reasons=reasons,
        risk_notes=risk_notes,
        policy_tags=["training_willing"] if str(row.get("willingness_to_train_flag")) == "1" else [],
    )


def _recommend_policies(
    conn: Any,
    tags: list[str],
    message: str,
    limit: int,
) -> list[EmploymentPolicyRecommendation]:
    message_tags = []
    if any(word in message for word in ["培训", "提升", "转行", "技能"]):
        message_tags.append("training_willing")
    matched_tags = set(tags + message_tags)
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT policy_id, title, target_group, conditions, benefits, apply_channel, source_name, source_url
            FROM employment_policy_rules
            WHERE enabled = TRUE
            ORDER BY policy_id
            """
        )
        rows = cur.fetchall()
    policies: list[EmploymentPolicyRecommendation] = []
    for row in rows:
        conditions = row.get("conditions") or {}
        if isinstance(conditions, str):
            try:
                conditions = json.loads(conditions)
            except json.JSONDecodeError:
                conditions = {}
        required_tags = set(conditions.get("tags") or [])
        overlap = matched_tags.intersection(required_tags)
        if overlap or not required_tags:
            policies.append(
                EmploymentPolicyRecommendation(
                    policy_id=int(row["policy_id"]),
                    title=str(row.get("title") or ""),
                    target_group=row.get("target_group"),
                    matched_reasons=[_tag_label(tag) for tag in sorted(overlap)] or ["通用就业服务政策"],
                    benefits=row.get("benefits"),
                    apply_channel=row.get("apply_channel"),
                    source_name=row.get("source_name"),
                    source_url=row.get("source_url"),
                    priority=80 + len(overlap) * 5 if overlap else 45,
                )
            )
    policies.sort(key=lambda item: item.priority, reverse=True)
    return policies[:limit]


def _build_career_actions(
    jobs: list[EmploymentJobRecommendation],
    policies: list[EmploymentPolicyRecommendation],
    profile: EmploymentSkillProfile,
) -> list[CareerActionItem]:
    missing_counter: Counter[str] = Counter()
    for job in jobs:
        for note in job.gap_notes:
            if "：" in note:
                for skill in note.split("：", 1)[1].split("、"):
                    if skill:
                        missing_counter[skill] += 1
    actions: list[CareerActionItem] = []
    if missing_counter:
        skills = [skill for skill, _ in missing_counter.most_common(4)]
        actions.append(
            CareerActionItem(
                title="补齐高频岗位技能",
                description="优先学习或补充项目证明：" + "、".join(skills),
                priority="high",
                related_skills=skills,
            )
        )
    if policies:
        actions.append(
            CareerActionItem(
                title="办理匹配政策服务",
                description=f"优先查看“{policies[0].title}”，确认申领条件、材料和办理渠道。",
                priority="medium",
                related_skills=[],
            )
        )
    if profile.desired_city:
        actions.append(
            CareerActionItem(
                title="缩小通勤范围并保存偏好",
                description=f"将期望城市设置为{profile.desired_city}，后续推荐会持续按本地岗位优先排序。",
                priority="low",
                related_skills=[],
            )
        )
    return actions[:3]


def _seed_policy_rules_if_empty(conn: Any) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS total FROM employment_policy_rules")
        if int(cur.fetchone()["total"] or 0) > 0:
            return
        policies = [
            (
                "高校毕业生就业见习与岗位推荐服务",
                "高校毕业生",
                {"tags": ["college_graduate"]},
                "提供就业见习岗位推荐、职业指导、求职登记和基层就业项目咨询。",
                "公共就业服务机构窗口/线上就业服务平台",
                "中国政府网：就业见习服务说明",
                "https://www.gov.cn/banshi/2012-11/29/content_2278416.htm",
            ),
            (
                "登记失业人员职业介绍与就业援助",
                "登记失业人员",
                {"tags": ["registered_unemployed", "unemployed"]},
                "提供职业介绍、岗位匹配、就业援助和跟踪回访服务。",
                "户籍地或常住地公共就业服务机构",
                "人力资源社会保障部：失业登记服务管理文件",
                "https://www.mohrss.gov.cn/xxgk2020/gzk/gz/202112/P020220120380275664522.pdf",
            ),
            (
                "就业困难人员精准帮扶",
                "就业困难人员",
                {"tags": ["employment_difficulty"]},
                "可申请一对一就业援助、公益性岗位推荐、社保补贴等政策咨询。",
                "街道/社区公共就业服务窗口",
                "中国政府网：就业补助资金管理办法",
                "https://www.gov.cn/zhengce/zhengceku/202401/content_6926462.htm",
            ),
            (
                "职业技能培训与技能提升服务",
                "有培训意愿人员",
                {"tags": ["training_willing", "training_needed"]},
                "推荐参加职业技能培训、创业培训或岗前培训，提升岗位匹配度。",
                "公共就业服务平台培训报名入口",
                "中国政府网：大规模职业技能提升培训行动指导意见",
                "https://www.gov.cn/zhengce/202503/content_7015738.htm",
            ),
            (
                "灵活就业与参保引导服务",
                "灵活就业/未参保人员",
                {"tags": ["uninsured"]},
                "提供灵活就业登记、社会保险参保指引和就业创业服务咨询。",
                "人社服务大厅或线上社保服务专区",
                "中国政府网：就业补助资金管理办法",
                "https://www.gov.cn/zhengce/zhengceku/202401/content_6926462.htm",
            ),
        ]
        cur.executemany(
            """
            INSERT INTO employment_policy_rules
                (title, target_group, region, conditions, benefits, apply_channel, source_name, source_url, enabled, created_at, updated_at)
            VALUES (%s, %s, '本地公共就业服务', %s::jsonb, %s, %s, %s, %s, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """,
            [
                (title, target, json.dumps(conditions, ensure_ascii=False), benefits, channel, source_name, source_url)
                for title, target, conditions, benefits, channel, source_name, source_url in policies
            ],
        )
        conn.commit()


def _count_recent_public_records(conn: Any) -> int:
    since = datetime.now() - timedelta(days=30)
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS total FROM employment_record_1 WHERE updated_at >= %s OR created_at >= %s", (since, since))
        record1 = int(cur.fetchone()["total"] or 0)
        cur.execute("SELECT COUNT(*) AS total FROM employment_record_2 WHERE created_at >= %s", (since,))
        record2 = int(cur.fetchone()["total"] or 0)
    return record1 + record2


def _extract_keywords(text: str, vocabulary: list[str]) -> list[str]:
    lower_text = text.lower()
    hits = []
    for keyword in vocabulary:
        if keyword.lower() in lower_text:
            hits.append(keyword)
    return _dedupe(hits)


def _semantic_skill_hits(required_skills: list[str], candidate_text: str) -> list[str]:
    lower_text = candidate_text.lower()
    hits: list[str] = []
    for skill in required_skills:
        aliases = [skill, *SKILL_MATCH_ALIASES.get(skill, [])]
        if any(alias.lower() in lower_text for alias in aliases):
            hits.append(skill)
    return _dedupe(hits)


def _semantic_role_hits(
    roles: list[str],
    candidate_text: str,
    row: dict[str, Any],
    skill_hits: list[str],
) -> list[str]:
    lower_text = candidate_text.lower()
    hits: list[str] = []
    desire_category = _as_int(row.get("desire_category"))
    for role in roles:
        category_codes = ROLE_CATEGORY_CODES.get(role, set())
        role_aliases = [role, *SKILL_MATCH_ALIASES.get(role, [])]
        if any(alias.lower() in lower_text for alias in role_aliases):
            hits.append(role)
            continue
        if desire_category is not None and desire_category in category_codes:
            hits.append(role)
            continue
        if role in ("会计", "财务", "出纳", "审计") and any(skill in skill_hits for skill in ["财务", "会计", "财务软件", "税务", "凭证", "纳税申报"]):
            hits.append(role)
        if role in ("客服", "销售", "行政", "文员", "助理") and any(skill in skill_hits for skill in ["沟通", "沟通能力", "普通话", "Office", "办公软件"]):
            hits.append(role)
    return _dedupe(hits)


def _education_meets(candidate_education: Any, required_education: str | None) -> bool:
    if not required_education or required_education == "不限":
        return False
    candidate_rank = _education_rank(str(candidate_education or ""))
    required_rank = _education_rank(required_education)
    return bool(candidate_rank and required_rank and candidate_rank >= required_rank)


def _education_rank(value: str) -> int | None:
    stripped = value.strip()
    if stripped in EDUCATION_CODE_RANKS:
        return EDUCATION_CODE_RANKS[stripped]
    for keyword, rank in EDUCATION_RANKS.items():
        if keyword in value:
            return rank
    return None


def _desire_salary_matches_job(desire_salary: Any, job_min: int | None, job_max: int | None) -> bool:
    code = _as_int(desire_salary)
    if code not in DESIRE_SALARY_RANGES or not (job_min or job_max):
        return False
    desire_min, desire_max = DESIRE_SALARY_RANGES[code]
    return _salary_overlaps(desire_min, desire_max, job_min, job_max)


def _as_int(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _extract_city(text: str) -> str | None:
    for city in CITY_KEYWORDS:
        if city in text:
            return city
    return None


def _extract_salary_range(text: str) -> tuple[int | None, int | None]:
    normalized = text.replace("－", "-").replace("—", "-").replace("~", "-").replace("到", "-")
    range_match = re.search(r"(\d+(?:\.\d+)?)(k|K|千|万)?\s*-\s*(\d+(?:\.\d+)?)(k|K|千|万)?", normalized)
    if range_match:
        first = _salary_number(range_match.group(1), range_match.group(2))
        second = _salary_number(range_match.group(3), range_match.group(4) or range_match.group(2))
        return (min(first, second), max(first, second))
    single = re.search(r"(\d+(?:\.\d+)?)(k|K|千|万)", normalized)
    if single:
        value = _salary_number(single.group(1), single.group(2))
        return value, value
    return None, None


def _salary_number(number: str, unit: str | None) -> int:
    value = float(number)
    if unit in ("万",):
        return int(value * 10000)
    if unit in ("k", "K", "千"):
        return int(value * 1000)
    return int(value)


def _extract_education(text: str) -> str | None:
    for edu in ["博士", "硕士", "本科", "大专", "专科", "高中", "中专", "学历不限", "不限"]:
        if edu in text:
            return "不限" if edu in ("学历不限", "不限") else edu
    return None


def _extract_experience(text: str) -> str | None:
    match = re.search(r"(\d+)\s*(?:-|到|~)?\s*(\d+)?\s*年", text)
    if not match:
        if "应届" in text:
            return "应届"
        if "经验不限" in text or "无经验" in text:
            return "不限"
        return None
    return f"{match.group(1)}-{match.group(2)}年" if match.group(2) else f"{match.group(1)}年以上"


def _build_title_from_roles(roles: list[str], message: str) -> str:
    if not roles:
        match = re.search(r"(?:招聘|招|需要|岗位[:：]?)([^，。,；;]{2,24})", message)
        return match.group(1).strip() if match else ""
    first = roles[0]
    if first in ("后端", "Java", "Python"):
        return f"{first if first != '后端' else ''}后端开发工程师".strip()
    if first == "前端":
        return "前端开发工程师"
    if first == "测试":
        return "测试工程师"
    if first == "会计":
        return "会计"
    return first if first.endswith(("工程师", "经理", "专员", "主管", "会计", "司机", "员", "师", "工")) else f"{first}专员"


def _salary_overlaps(
    user_min: int | None,
    user_max: int | None,
    job_min: int | None,
    job_max: int | None,
) -> bool:
    if not (user_min or user_max) or not (job_min or job_max):
        return False
    left_min = user_min or user_max or 0
    left_max = user_max or user_min or 0
    right_min = job_min or job_max or 0
    right_max = job_max or job_min or 0
    return max(left_min, right_min) <= min(left_max, right_max)


def _public_tags_from_records(record1: dict[str, Any] | None, record2: dict[str, Any] | None) -> list[str]:
    tags: list[str] = []
    if record1:
        if str(record1.get("employed_flag")) == "2":
            tags.append("unemployed")
        if str(record1.get("willingness_to_train_flag")) == "1":
            tags.append("training_willing")
    if record2:
        tags.extend(_tags_from_record2(record2))
    return _dedupe(tags)


def _tags_from_record2(row: dict[str, Any]) -> list[str]:
    tags = []
    if str(row.get("colleges_is")) == "1":
        tags.append("college_graduate")
    if str(row.get("urban_hard_obt_empt_is")) == "1":
        tags.append("employment_difficulty")
    if str(row.get("djsy_is")) == "1":
        tags.append("registered_unemployed")
    if str(row.get("insure_is")) == "0":
        tags.append("uninsured")
    if str(row.get("insitutions_accepted")) == "0":
        tags.append("training_needed")
    if str(row.get("obt_empt_status")) != "1":
        tags.append("unemployed")
    return _dedupe(tags)


def _tags_from_profile(profile: dict[str, Any], message: str) -> list[str]:
    tags = []
    status = str(profile.get("current_status") or "").lower()
    if "unemployed" in status or "离职" in status or "失业" in status or "looking" in status:
        tags.append("unemployed")
    if any(word in message for word in ["培训", "技能", "转行", "提升"]):
        tags.append("training_willing")
    return tags


def _skills_from_public(public_context: dict[str, Any]) -> list[str]:
    record2 = public_context.get("record2") or {}
    raw = str(record2.get("special_skill") or "")
    if not raw:
        return []
    parts = re.split(r"[,，/、;；\s]+", raw)
    return [part for part in parts if part]


def _education_from_public(public_context: dict[str, Any]) -> str | None:
    record2 = public_context.get("record2") or {}
    if record2.get("edu_degree"):
        return str(record2["edu_degree"])
    record1 = public_context.get("record1") or {}
    return str(record1["education_degree"]) if record1.get("education_degree") else None


def _first_education(resume: dict[str, Any]) -> str | None:
    educations = resume.get("educations")
    if isinstance(educations, list) and educations:
        first = educations[0]
        if isinstance(first, dict):
            return first.get("degree") or first.get("school")
    return None


def _mask_id_card(value: Any) -> str | None:
    if not value:
        return None
    raw = str(value).strip()
    if len(raw) < 10:
        return "*" * len(raw)
    return raw[:6] + "*" * (len(raw) - 10) + raw[-4:]


def _tag_label(tag: str) -> str:
    return {
        "college_graduate": "高校毕业生",
        "registered_unemployed": "登记失业",
        "employment_difficulty": "就业困难人员",
        "training_willing": "有培训意愿",
        "training_needed": "需要培训服务",
        "uninsured": "未参保/需参保引导",
        "unemployed": "未就业/求职中",
    }.get(tag, tag)


def _dedupe(values: list[str]) -> list[str]:
    result = []
    seen = set()
    for value in values:
        normalized = str(value).strip()
        if not normalized or normalized.lower() in seen:
            continue
        seen.add(normalized.lower())
        result.append(normalized)
    return result


def _join_or_default(values: list[str], default: str) -> str:
    return "、".join(values) if values else default
