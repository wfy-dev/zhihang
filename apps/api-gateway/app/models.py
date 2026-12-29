from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class EducationItem(BaseModel):
    school: str = ""
    degree: str = ""
    major: str = ""
    start_date: str = ""
    end_date: str = ""
    courses: list[str] = Field(default_factory=list)  # 相关课程列表


from pydantic import BaseModel, Field, model_validator

class ProjectItem(BaseModel):
    name: str = ""
    role: str = ""
    highlights: str = ""


class ResumeProfile(BaseModel):
    name: str = ""
    phone: str = ""
    email: str = ""
    city: str = ""
    target_role: str = ""
    target_salary: str = ""
    skills: list[str] = Field(default_factory=list)
    educations: list[EducationItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    raw_text: str = ""
    source_file_name: str = ""
    updated_at: str = ""

    @model_validator(mode='before')
    @classmethod
    def normalize_data(cls, values: Any) -> Any:
        if not isinstance(values, dict):
            return values

        import datetime
        for k, v in list(values.items()):
            if v is None:
                values[k] = ""
            elif isinstance(v, datetime.datetime):
                values[k] = v.isoformat()

        # Normalize skills: from [{"category": "...", "items": [...]}] to [...]
        skills = values.get('skills', [])
        if skills and isinstance(skills[0], dict):
            flat_skills = []
            for s in skills:
                flat_skills.extend(s.get('items') or [])
            values['skills'] = flat_skills

        # Normalize educations
        educations = values.get('educations') or values.get('education') or []
        for e in educations:
            if 'period' in e and ('start_date' not in e or not e['start_date']):
                parts = e['period'].split('-')
                e['start_date'] = parts[0].strip() if len(parts) > 0 else ''
                e['end_date'] = parts[1].strip() if len(parts) > 1 else ''
        if 'education' in values:
            values['educations'] = educations

        # Normalize projects
        projects = values.get('projects') or []
        for p in projects:
            if 'description' in p and not p.get('highlights'):
                p['highlights'] = p['description']
        values['projects'] = projects

        return values


class HealthResponse(BaseModel):
    status: str
    service: str


class SaveProfileResponse(BaseModel):
    message: str


class AuthRegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)
    email: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    role_type: Literal["job_seeker", "hr"] = "job_seeker"


class AuthLoginRequest(BaseModel):
    account: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=128)


class AuthUser(BaseModel):
    user_id: int
    username: str
    phone: str | None = None
    email: str | None = None
    role_type: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: AuthUser


class LearningRecommendationRequest(BaseModel):
    user_id: int = Field(ge=1)
    target_job_id: int = Field(ge=1)
    available_hours_per_week: int | None = Field(default=None, ge=1)
    target_weeks: int | None = Field(default=None, ge=1)
    persist: bool = False


class AbilityScores(BaseModel):
    professional_skill: int = Field(ge=0, le=100)
    project_experience: int = Field(ge=0, le=100)
    communication: int = Field(ge=0, le=100)
    learning_ability: int = Field(ge=0, le=100)
    pressure_resilience: int = Field(ge=0, le=100)


class SkillMasteryItem(BaseModel):
    skill: str
    category: str | None = None
    mastery_score: int = Field(ge=0, le=100)
    mastery_level: str
    evidence: list[str] = Field(default_factory=list)


class AbilityEvaluationResponse(BaseModel):
    user_id: int | None = None
    ability_scores: AbilityScores
    skill_masteries: list[SkillMasteryItem] = Field(default_factory=list)
    summary: str
    snapshot_time: str | None = None


class JobRequiredSkillItem(BaseModel):
    skill_id: int
    skill_name: str
    category: str | None = None
    is_must: bool = False
    importance: int = Field(ge=1, le=5)


class JobSkillTreeNode(BaseModel):
    category: str
    skills: list[JobRequiredSkillItem] = Field(default_factory=list)


class JobRequirementProfileResponse(BaseModel):
    job_id: int
    title: str
    company_name: str | None = None
    category: str | None = None
    description: str | None = None
    requirements: str | None = None
    ability_expectations: AbilityScores
    required_skills: list[JobRequiredSkillItem] = Field(default_factory=list)
    skill_tree: list[JobSkillTreeNode] = Field(default_factory=list)
    source: str
    confidence: float = Field(ge=0, le=1)


class JobCreateRequest(BaseModel):
    company_id: int | None = None
    title: str = Field(min_length=1, max_length=100)
    category: str | None = Field(default=None, max_length=50)
    description: str | None = None
    requirements: str | None = None
    salary_type: str = Field(default="month", max_length=20)
    salary_min: int | None = None
    salary_max: int | None = None
    city: str | None = Field(default=None, max_length=50)
    experience_required: str | None = Field(default=None, max_length=20)
    education_required: str | None = Field(default=None, max_length=20)
    status: str = Field(default="pending", max_length=30)
    close_time: datetime | None = None


class JobUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    category: str | None = Field(default=None, max_length=50)
    description: str | None = None
    requirements: str | None = None
    salary_type: str | None = Field(default=None, max_length=20)
    salary_min: int | None = None
    salary_max: int | None = None
    city: str | None = Field(default=None, max_length=50)
    experience_required: str | None = Field(default=None, max_length=20)
    education_required: str | None = Field(default=None, max_length=20)
    status: str | None = Field(default=None, max_length=30)
    close_time: datetime | None = None


class JobStatusUpdateRequest(BaseModel):
    status: str = Field(min_length=1, max_length=30)


class JobItem(BaseModel):
    job_id: int
    company_id: int
    company_name: str | None = None
    title: str
    category: str | None = None
    description: str | None = None
    requirements: str | None = None
    salary_type: str
    salary_min: int | None = None
    salary_max: int | None = None
    city: str | None = None
    experience_required: str | None = None
    education_required: str | None = None
    status: str
    publish_time: str | None = None
    close_time: str | None = None
    created_by: int | None = None
    created_at: str
    updated_at: str
    is_favorited: bool = False


class JobListResponse(BaseModel):
    items: list[JobItem] = Field(default_factory=list)
    page: int
    page_size: int
    total: int


class ActionMessageResponse(BaseModel):
    message: str


class ApplicationCreateRequest(BaseModel):
    resume_id: int | None = None
    cover_letter: str | None = None


class ApplicationStatusUpdateRequest(BaseModel):
    status: str = Field(min_length=1, max_length=30)
    remark: str | None = Field(default=None, max_length=255)


class ApplicationStatusLogItem(BaseModel):
    log_id: int
    from_status: str | None = None
    to_status: str
    operator_id: int | None = None
    operator_type: str | None = None
    remark: str | None = None
    created_at: str


class ApplicationItem(BaseModel):
    application_id: int
    job_id: int
    job_title: str
    company_name: str | None = None
    resume_id: int
    status: str
    match_score: float | None = None
    cover_letter: str | None = None
    applied_time: str
    last_update: str


class ApplicationListResponse(BaseModel):
    items: list[ApplicationItem] = Field(default_factory=list)
    page: int
    page_size: int
    total: int


class ApplicationDetailResponse(BaseModel):
    application: ApplicationItem
    logs: list[ApplicationStatusLogItem] = Field(default_factory=list)


class ProfileUpdateRequest(BaseModel):
    real_name: str | None = Field(default=None, max_length=50)
    gender: str | None = Field(default=None, max_length=20)
    birth_date: date | None = None
    current_status: str | None = Field(default=None, max_length=30)
    desired_job_title: str | None = Field(default=None, max_length=100)
    desired_city: str | None = Field(default=None, max_length=50)
    mbti_type: str | None = Field(default=None, max_length=10)
    holland_code: str | None = Field(default=None, max_length=10)
    salary_expectation_min: int | None = None
    salary_expectation_max: int | None = None


class ProfileMeResponse(BaseModel):
    user: AuthUser
    real_name: str | None = None
    gender: str | None = None
    birth_date: str | None = None
    current_status: str | None = None
    desired_job_title: str | None = None
    desired_city: str | None = None
    mbti_type: str | None = None
    holland_code: str | None = None
    salary_expectation_min: int | None = None
    salary_expectation_max: int | None = None
    latest_resume: ResumeProfile | None = None
    updated_at: str | None = None


class ResumeItem(BaseModel):
    resume_id: int
    version: int
    file_name: str | None = None
    file_url: str | None = None
    is_default: bool
    updated_at: str
    created_at: str


class ResumeListResponse(BaseModel):
    items: list[ResumeItem] = Field(default_factory=list)
    page: int
    page_size: int
    total: int


class ResumeDetailResponse(BaseModel):
    resume: ResumeItem
    profile: ResumeProfile | None = None


class DashboardMetricItem(BaseModel):
    key: str
    label: str
    value: str


class AnnouncementItem(BaseModel):
    announcement_id: int
    title: str
    content: str
    publish_time: str | None = None


class JobseekerDashboardResponse(BaseModel):
    metrics: list[DashboardMetricItem] = Field(default_factory=list)
    recommended_jobs: list[JobItem] = Field(default_factory=list)
    recent_applications: list[ApplicationItem] = Field(default_factory=list)
    announcements: list[AnnouncementItem] = Field(default_factory=list)
    unread_notifications: int
    pending_todos: int


class HrDashboardResponse(BaseModel):
    metrics: list[DashboardMetricItem] = Field(default_factory=list)
    recent_jobs: list[JobItem] = Field(default_factory=list)
    recent_applications: list[ApplicationItem] = Field(default_factory=list)
    announcements: list[AnnouncementItem] = Field(default_factory=list)
    unread_notifications: int
    pending_todos: int


class NotificationItem(BaseModel):
    notification_id: int
    biz_type: str | None = None
    biz_id: int | None = None
    title: str
    content: str
    is_read: bool
    read_at: str | None = None
    created_at: str


class NotificationListResponse(BaseModel):
    items: list[NotificationItem] = Field(default_factory=list)
    page: int
    page_size: int
    total: int


class TodoCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=255)
    priority: str = Field(default="medium", max_length=20)
    action_url: str | None = Field(default=None, max_length=255)
    due_at: datetime | None = None


class TodoStatusUpdateRequest(BaseModel):
    status: str = Field(min_length=1, max_length=20)


class TodoItem(BaseModel):
    todo_id: int
    title: str
    description: str | None = None
    status: str
    priority: str | None = None
    action_url: str | None = None
    due_at: str | None = None
    created_at: str
    updated_at: str


class TodoListResponse(BaseModel):
    items: list[TodoItem] = Field(default_factory=list)
    page: int
    page_size: int
    total: int


class InterviewExpRecommendRequest(BaseModel):
    target_job_title: str = ""
    target_job_tags: list[str] = Field(default_factory=list)
    weakness_dimensions: list[str] = Field(default_factory=list)
    dimension_gap_scores: dict[str, float] | None = None
    user_skills: list[str] = Field(default_factory=list)
    exclude_exp_ids: list[str] = Field(default_factory=list)
    top_n: int = Field(default=10, ge=1, le=20)
    include_debug: bool = False


class InterviewExpRecommendationItem(BaseModel):
    exp_id: str
    title: str
    company: str
    job_role: str
    publish_time: str
    score: float
    tags: list[str] = Field(default_factory=list)
    matched_weakness_dimensions: list[str] = Field(default_factory=list)
    reason: str
    ai_summary: str
    high_frequency_questions: list[str] = Field(default_factory=list)
    score_breakdown: dict[str, float] | None = None


class InterviewExpRecommendStats(BaseModel):
    candidate_count: int = Field(ge=0)
    returned_count: int = Field(ge=0)
    requested_top_n: int = Field(ge=1)
    used_fallback: int = Field(ge=0, le=1)
    exclude_count: int = Field(default=0, ge=0)
    average_score: float = Field(default=0.0, ge=0)


class InterviewExpRecommendResponse(BaseModel):
    request_id: str
    generated_at: str
    target_job_title: str
    items: list[InterviewExpRecommendationItem] = Field(default_factory=list)
    stats: InterviewExpRecommendStats


class InterviewWorkflowRequest(BaseModel):
    target_job_title: str = Field(min_length=1, max_length=100)
    request_id: str | None = Field(default=None, max_length=64)


class InterviewWorkflowResponse(BaseModel):
    request_id: str
    status: str
    user_id: str
    target_job_title: str
    started_at: str
    interview_session: dict[str, Any] | None = None
    diagnosis_report: dict[str, Any] | None = None
    learning_path: dict[str, Any] | None = None
    errors: list[str] = Field(default_factory=list)
    observability: dict[str, Any] | None = None


class InterviewWorkflowHistoryItem(InterviewWorkflowResponse):
    invoked_at: str | None = None


class InterviewWorkflowHistoryListResponse(BaseModel):
    items: list[InterviewWorkflowHistoryItem] = Field(default_factory=list)
    page: int
    page_size: int
    total: int


class InterviewChatSessionCreateRequest(BaseModel):
    target_job_title: str = Field(min_length=1, max_length=100)
    request_id: str | None = Field(default=None, max_length=64)
    interview_mode: Literal["text", "voice"] = "text"


class InterviewChatMessageRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=4000)


class InterviewChatActionRequest(BaseModel):
    action: Literal["hint", "skip", "redo", "pause", "resume", "finish"]


class InterviewChatMessageItem(BaseModel):
    role: Literal["interviewer", "candidate", "system"]
    content: str
    timestamp: str
    phase: str | None = None
    question_order: int | None = None


class InterviewChatRealtimeFeedback(BaseModel):
    score: float | None = None
    feedback: str | None = None
    dimension_hint: str | None = None


class InterviewChatSessionSnapshot(BaseModel):
    session_id: int
    request_id: str
    user_id: str
    target_job_title: str
    status: str
    interview_mode: str
    current_stage: str
    started_at: str | None = None
    ended_at: str | None = None
    total_answered: int = 0
    total_questions: int = 0
    can_finalize: bool = False
    pending_question_order: int | None = None
    messages: list[InterviewChatMessageItem] = Field(default_factory=list)
    latest_feedback: InterviewChatRealtimeFeedback | None = None


class InterviewChatMessageResponse(BaseModel):
    session: InterviewChatSessionSnapshot
    next_question: str | None = None


class InterviewChatActionResponse(BaseModel):
    session: InterviewChatSessionSnapshot
    action_message: str
    next_question: str | None = None


class InterviewChatReportResponse(InterviewWorkflowResponse):
    session_id: int


# ──────────────────── 岗位推荐引擎模型 ────────────────────

class JobRecommendRequest(BaseModel):
    """首页推荐请求"""
    user_skills: list[str] = Field(default_factory=list)
    user_education: str | None = None
    user_city: str | None = None
    user_salary_expect: int | None = None
    top_n: int = Field(default=20, ge=1, le=50)


class JobRecommendCandidate(BaseModel):
    """推荐结果中的单个岗位"""
    id: str
    title: str = ""
    company: str = ""
    city: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    required_skills: list[str] = Field(default_factory=list)
    required_education: str = ""
    match_score: int = 0
    match_summary: str = ""
    match_skill_score: float = 0.0
    match_edu_score: float = 0.0
    match_city_score: float = 0.0
    match_salary_score: float = 0.0
    match_skills: list[str] = Field(default_factory=list)
    match_missing: list[str] = Field(default_factory=list)
    match_highlights: list[str] = Field(default_factory=list)
    match_gaps: list[str] = Field(default_factory=list)
    rerank_order: int | None = None


class JobRecommendResponse(BaseModel):
    """首页推荐响应"""
    candidates: list[JobRecommendCandidate] = Field(default_factory=list)
    stats: dict[str, int] = Field(default_factory=dict)
    recall_count: int = 0
    coarse_count: int = 0
    fine_count: int = 0
    rerank_count: int = 0


class JobMatchRequest(BaseModel):
    """单岗位匹配分析请求"""
    user_skills: list[str] = Field(default_factory=list)
    user_education: str | None = None
    user_city: str | None = None
    user_salary_expect: int | None = None


class JobMatchResponse(BaseModel):
    """单岗位匹配分析响应"""
    job_id: str
    job_title: str = ""
    company: str = ""
    city: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    required_skills: list[str] = Field(default_factory=list)
    required_education: str = ""
    match_score: int = 0
    match_skill_score: float = 0.0
    match_edu_score: float = 0.0
    match_city_score: float = 0.0
    match_salary_score: float = 0.0
    match_summary: str = ""
    match_skills: list[str] = Field(default_factory=list)
    match_missing: list[str] = Field(default_factory=list)
    match_extra: list[str] = Field(default_factory=list)
    match_highlights: list[str] = Field(default_factory=list)
    match_gaps: list[str] = Field(default_factory=list)


class JobSimilarRequest(BaseModel):
    """相似岗位推荐请求"""
    top_n: int = Field(default=10, ge=1, le=20)
    exclude_job_id: str | None = None


class JobSimilarItem(BaseModel):
    """相似岗位中单个条目"""
    job_id: int = Field(..., description="岗位ID")
    title: str = Field("", description="岗位标题")
    company_name: str | None = Field(None, description="公司名称")
    city: str | None = Field(None, description="城市")
    salary_min: int | None = Field(None, description="最低薪资")
    salary_max: int | None = Field(None, description="最高薪资")
    similarity_score: float = Field(0.0, description="相似度分数")
    common_skills: list[str] = Field(default_factory=list, description="共同技能")


class JobSimilarResponse(BaseModel):
    """相似岗位推荐响应"""
    source_job_id: int = Field(..., description="参考岗位ID")
    similar_jobs: list[JobSimilarItem] = Field(default_factory=list, description="相似岗位列表")
    total: int = Field(0, description="相似岗位总数")


# ==================== 数据认领相关模型 ====================

class DataClaimFindRequest(BaseModel):
    """查找匹配的外部数据记录请求"""
    id_card: str = Field(..., min_length=15, max_length=18, description="身份证号")
    data_source: Literal["record1", "record2"] = Field("record1", description="数据源类型")


class ExternalRecordMatchItem(BaseModel):
    """外部数据匹配记录项"""
    id: int = Field(..., description="记录ID")
    name: str = Field("", description="姓名")
    idcard_number: str | None = Field(None, description="身份证号（脱敏）")
    phone: str | None = Field(None, description="手机号")
    employment_company_name: str | None = Field(None, description="就业单位")
    education_degree: str | None = Field(None, description="学历")
    matched_field: str = Field("", description="匹配字段")


class DataClaimFindResponse(BaseModel):
    """查找匹配记录响应"""
    records: list[ExternalRecordMatchItem] = Field(default_factory=list, description="匹配的记录列表")
    total: int = Field(0, description="匹配数量")


class DataClaimSubmitRequest(BaseModel):
    """提交数据认领申请请求"""
    data_source: Literal["record1", "record2"] = Field(..., description="数据源类型")
    external_record_id: int = Field(..., gt=0, description="外部记录ID")
    id_card: str = Field(..., min_length=15, max_length=18, description="身份证号")
    name: str = Field(..., min_length=1, max_length=50, description="姓名")


class DataClaimSubmitResponse(BaseModel):
    """提交认领申请响应"""
    claim_id: int = Field(..., description="认领记录ID")
    status: str = Field("pending", description="状态（pending:待审核）")
    message: str = Field("认领申请已提交，等待审核", description="提示信息")


class DataClaimRecord(BaseModel):
    """认领记录"""
    id: int = Field(..., description="认领记录ID")
    user_id: int = Field(..., description="用户ID")
    data_source: str = Field(..., description="数据源类型")
    external_record_id: int = Field(..., description="外部记录ID")
    id_card: str = Field(..., description="身份证号")
    name: str = Field(..., description="姓名")
    status: str = Field(..., description="状态（pending/approved/rejected/cancelled）")
    reviewed_by: int | None = Field(None, description="审核人ID")
    reviewed_at: str | None = Field(None, description="审核时间")
    review_remark: str | None = Field(None, description="审核备注")
    created_at: str = Field(..., description="创建时间")


class DataClaimListResponse(BaseModel):
    """获取认领记录列表响应"""
    claims: list[DataClaimRecord] = Field(default_factory=list, description="认领记录列表")
    total: int = Field(0, description="总数")


class DataClaimReviewRequest(BaseModel):
    """审核认领申请请求（管理员）"""
    approved: bool = Field(..., description="是否通过")
    remark: str | None = Field(None, max_length=500, description="审核备注")


# ==================== HR外部人才库检索相关模型 ====================

class TalentSearchRequest(BaseModel):
    """人才搜索请求"""
    keyword: str | None = Field(None, max_length=100, description="关键词搜索（姓名/技能/公司）")
    name: str | None = Field(None, max_length=50, description="姓名")
    education: str | None = Field(None, description="学历要求")
    skill: str | None = Field(None, max_length=100, description="技能要求")
    employment_status: Literal["employed", "unemployed", "all"] | None = Field("all", description="就业状态")
    data_source: Literal["record1", "record2", "both"] | None = Field("both", description="数据源")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")


class TalentItem(BaseModel):
    """人才搜索结果项"""
    id: int = Field(..., description="记录ID")
    data_source: str = Field(..., description="数据源类型（record1/record2）")
    name: str = Field("", description="姓名")
    id_card_masked: str | None = Field(None, description="身份证号（脱敏）")
    phone: str | None = Field(None, description="手机号")
    education: str | None = Field(None, description="学历")
    skills: str | None = Field(None, description="技能")
    company: str | None = Field(None, description="当前/最近就业公司")
    employment_status: str | None = Field(None, description="就业状态")
    age: int | None = Field(None, description="年龄")
    gender: str | None = Field(None, description="性别")
    location: str | None = Field(None, description="所在地")


class TalentSearchResponse(BaseModel):
    """人才搜索响应"""
    talents: list[TalentItem] = Field(default_factory=list, description="人才列表")
    total: int = Field(0, description="总数")
    page: int = Field(1, description="当前页码")
    page_size: int = Field(20, description="每页数量")


class TalentDetailResponse(BaseModel):
    """人才详情响应"""
    id: int = Field(..., description="记录ID")
    data_source: str = Field(..., description="数据源类型")
    name: str = Field("", description="姓名")
    id_card_masked: str | None = Field(None, description="身份证号（脱敏）")
    phone: str | None = Field(None, description="手机号")
    email: str | None = Field(None, description="邮箱")
    gender: str | None = Field(None, description="性别")
    age: int | None = Field(None, description="年龄")
    location: str | None = Field(None, description="所在地")
    education: str | None = Field(None, description="学历")
    major: str | None = Field(None, description="专业")
    skills: str | None = Field(None, description="技能")
    work_experience: str | None = Field(None, description="工作经验")
    company: str | None = Field(None, description="当前/最近就业公司")
    position: str | None = Field(None, description="职位")
    salary: str | None = Field(None, description="薪资")
    employment_status: str | None = Field(None, description="就业状态")
    labour_force_flag: str | None = Field(None, description="劳动能力标志")
    created_at: str | None = Field(None, description="创建时间")
    updated_at: str | None = Field(None, description="更新时间")


class TopSkillItem(BaseModel):
    """热门技能项"""
    skill: str
    count: int


class TalentStatisticsResponse(BaseModel):
    """人才库统计响应"""
    total_count: int = Field(0, description="总人数")
    employed_count: int = Field(0, description="已就业人数")
    unemployed_count: int = Field(0, description="未就业人数")
    education_distribution: dict[str, int] = Field(default_factory=dict, description="学历分布")
    top_skills: list[TopSkillItem] = Field(default_factory=list, description="热门技能TOP10")
