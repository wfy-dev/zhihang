from __future__ import annotations
import asyncio
import importlib.util
import json
import hashlib
import os
import re
import sys

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from algorithms.recommendation.learning import (
    analyze_gap,
    build_learning_recommendation,
)

# === fky 相似用户推荐算法导入 ===
from algorithms.recommendation.similar_user.code.user_similarity import (
    get_top_k_similar as _similar_users_algo,
)
from algorithms.recommendation.similar_user.code.collaborative_recommend import (
    aggregate_recommendations as _collaborative_algo,
)

from algorithms.agents.common.schema_validator import SchemaValidationError, validate_with_schema

from .ability_evaluator import ability_scores_to_radar_payload, evaluate_resume_profile
from .auth_utils import hash_password, issue_access_token, verify_access_token, verify_password
from .db import get_db_connection
from .employment_agent import (
    CompanyProfileSummary,
    EmploymentAgentAdminOverviewResponse,
    HrCandidateRecommendRequest,
    HrCandidateRecommendResponse,
    HrAgentChatRequest,
    HrAgentChatResponse,
    HrJobDraftRequest,
    HrJobDraftResponse,
    JobseekerAgentRequest,
    JobseekerAgentResponse,
    build_hr_job_draft,
    get_admin_agent_overview,
    get_hr_company_profile,
    recommend_hr_candidates,
    run_hr_agent_chat,
    run_jobseeker_agent,
)
from .job_requirement_repository import fetch_job_requirement_profile
from .learning_repository import (
    fetch_learning_context,
    fetch_learning_jobs,
    fetch_learning_knowledge_base,
    fetch_learning_users,
    save_learning_recommendation,
)
from .models import (
    ActionMessageResponse,
    AbilityEvaluationResponse,
    AbilityScores,
    AnnouncementItem,
    ApplicationCreateRequest,
    ApplicationDetailResponse,
    ApplicationItem,
    ApplicationListResponse,
    ApplicationStatusLogItem,
    ApplicationStatusUpdateRequest,
    AuthLoginRequest,
    AuthRegisterRequest,
    AuthResponse,
    AuthUser,
    DashboardMetricItem,
    HealthResponse,
    LearningRecommendationRequest,
    HrDashboardResponse,
    InterviewExpRecommendRequest,
    InterviewExpRecommendResponse,
    InterviewExpRecommendStats,
    InterviewExpRecommendationItem,
    InterviewChatActionRequest,
    InterviewChatActionResponse,
    InterviewChatMessageRequest,
    InterviewChatMessageResponse,
    InterviewChatReportResponse,
    JobRecommendRequest,
    JobRecommendCandidate,
    JobRecommendResponse,
    JobMatchRequest,
    JobMatchResponse,
    JobSimilarRequest,
    JobSimilarItem,
    JobSimilarResponse,
    InterviewChatSessionCreateRequest,
    InterviewChatSessionSnapshot,
    InterviewWorkflowHistoryItem,
    InterviewWorkflowHistoryListResponse,
    InterviewWorkflowRequest,
    InterviewWorkflowResponse,
    JobseekerDashboardResponse,
    JobCreateRequest,
    JobItem,
    JobListResponse,
    JobRequirementProfileResponse,
    JobStatusUpdateRequest,
    JobUpdateRequest,
    NotificationItem,
    NotificationListResponse,
    ProfileMeResponse,
    ProfileUpdateRequest,
    ResumeDetailResponse,
    ResumeItem,
    ResumeListResponse,
    ResumeProfile,
    SaveProfileResponse,
    TodoCreateRequest,
    TodoItem,
    TodoListResponse,
    TodoStatusUpdateRequest,
    DataClaimFindRequest,
    ExternalRecordMatchItem,
    DataClaimFindResponse,
    DataClaimSubmitRequest,
    DataClaimSubmitResponse,
    DataClaimRecord,
    DataClaimListResponse,
    DataClaimReviewRequest,
    TalentSearchRequest,
    TalentItem,
    TalentSearchResponse,
    TalentDetailResponse,
    TalentStatisticsResponse,
    TopSkillItem,
)
from .parser import extract_resume_text, parse_resume_text

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# === 确保 LLM 环境变量同步到 OpenAI 原生环境变量（兼容 langchain_openai） ===
if os.getenv("LLM_API_KEY") and not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = os.getenv("LLM_API_KEY", "")
if os.getenv("LLM_BASE_URL") and not os.getenv("OPENAI_BASE_URL"):
    os.environ["OPENAI_BASE_URL"] = os.getenv("LLM_BASE_URL", "")

JOB_ALLOWED_STATUSES = {"pending", "published", "closed", "offline"}
APPLICATION_ALLOWED_STATUSES = {"applied", "reviewing", "interview", "offer", "hired", "rejected", "withdrawn"}
APPLICATION_ACTIVE_STATUSES = {"applied", "reviewing", "interview", "offer"}
TODO_ALLOWED_STATUSES = {"pending", "completed", "cancelled"}
TODO_ALLOWED_PRIORITIES = {"low", "medium", "high", "urgent"}

# 学历代码映射表（根据数据库注释）
EDUCATION_DEGREE_MAP = {
    # record1 表的代码映射 - 旧版代码（1-10）
    "1": "未上过学",
    "2": "学前教育",
    "3": "小学",
    "4": "初中",
    "5": "高中",
    "6": "中专",
    "7": "大学专科",
    "8": "大学本科",
    "9": "硕士研究生",
    "10": "博士研究生",
    # record1 表的代码映射 - 新版详细代码
    "11": "博士研究生毕业",
    "12": "博士研究生结业",
    "13": "博士研究生肄业",
    "14": "硕士研究生毕业",
    "15": "硕士研究生结业",
    "16": "硕士研究生肄业",
    "17": "研究生班毕业",
    "18": "研究生班结业",
    "19": "研究生班肄业",
    "21": "大学本科毕业",
    "22": "大学本科结业",
    "23": "大学本科肄业",
    "28": "大学普通班毕业",
    "31": "大学专科毕业",
    "32": "大学专科结业",
    "33": "大学专科肄业",
    "41": "中等专科毕业",
    "42": "中等专科结业",
    "43": "中等专科肄业",
    "44": "职业高中毕业",
    "45": "职业高中结业",
    "46": "职业高中肄业",
    "47": "技工学校毕业",
    "48": "技工学校结业",
    "49": "技工学校肄业",
    "61": "普通高中毕业",
    "62": "普通高中结业",
    "63": "普通高中肄业",
    "71": "初中毕业",
    "73": "初中肄业",
    "81": "小学毕业",
    "83": "小学肄业",
    "90": "其他",
}


def convert_education_degree(degree_code: str) -> str:
    """将学历代码转换为中文名称"""
    if not degree_code or degree_code.strip() == "":
        return "未填写"
    
    # 先尝试直接映射
    if degree_code in EDUCATION_DEGREE_MAP:
        return EDUCATION_DEGREE_MAP[degree_code]
    
    # 如果已经是中文，直接返回
    if any(ch.isalpha() for ch in degree_code):
        return degree_code
    
    # 默认返回原值
    return degree_code


def normalize_education_name(edu_name: str) -> str:
    """
    归一化学历名称，将相似的学历合并为统一的标准名称
    例如："初中毕业"、"初中肄业" → "初中"
    """
    if not edu_name or edu_name == "未填写":
        return "未填写"
    
    # 定义归一化规则（按层级从高到低）
    normalization_rules = [
        # 博士研究生层
        (["博士", "博士研究生", "博士研究生毕业", "博士研究生结业", "博士研究生肄业"], "博士研究生"),
        
        # 硕士研究生层
        (["硕士", "硕士研究生", "硕士研究生毕业", "硕士研究生结业", "硕士研究生肄业", 
          "研究生班", "研究生班毕业", "研究生班结业", "研究生班肄业"], "硕士研究生"),
        
        # 本科层
        (["本科", "大学本科", "大学本科毕业", "大学本科结业", "大学本科肄业", 
          "大学普通班", "大学普通班毕业"], "大学本科"),
        
        # 专科层
        (["大专", "大学专科", "大学专科毕业", "大学专科结业", "大学专科肄业"], "大学专科"),
        
        # 中专/职高/技校层（合并为中职）
        (["中专", "中等专科", "中等专科毕业", "中等专科结业", "中等专科肄业",
          "职高", "职业高中", "职业高中毕业", "职业高中结业", "职业高中肄业",
          "技校", "技工学校", "技工学校毕业", "技工学校结业", "技工学校肄业"], "中职/中专"),
        
        # 高中层
        (["高中", "普通高中", "普通高中毕业", "普通高中结业", "普通高中肄业"], "普通高中"),
        
        # 初中层
        (["初中", "初中毕业", "初中肄业"], "初中"),
        
        # 小学层
        (["小学", "小学毕业", "小学肄业"], "小学"),
        
        # 其他
        (["其他", "未上过学", "学前教育"], "其他"),
    ]
    
    # 匹配规则
    for keywords, normalized_name in normalization_rules:
        if any(keyword in edu_name for keyword in keywords):
            return normalized_name
    
    # 如果没有匹配到，返回原名称
    return edu_name


def mask_id_card(id_card: Any) -> str | None:
    """Return a privacy-safe ID card display value."""
    if not id_card:
        return None
    raw = str(id_card).strip()
    if len(raw) < 10:
        return "*" * len(raw)
    return raw[:6] + "*" * (len(raw) - 10) + raw[-4:]


def gender_label(value: Any) -> str | None:
    value_text = str(value).strip() if value is not None else ""
    if value_text == "1":
        return "男"
    if value_text == "2":
        return "女"
    return None


def record1_employment_status(value: Any) -> str:
    return "已就业" if str(value).strip() == "1" else "未就业"


def record2_employment_status(value: Any) -> str:
    return "已就业" if str(value).strip() == "1" else "未就业"


INTERVIEW_EXP_ALLOWED_DIMENSIONS = {
    "professional_skill",
    "project_experience",
    "communication",
    "learning_ability",
    "pressure_resistance",
    "career_fit",
}
INTERVIEW_CHAT_PHASES = (
    "self_intro",
    "skill_probe",
    "project_deep_dive",
    "pressure_simulation",
    "follow_up_1",
    "follow_up_2",
    "follow_up_3",
)
INTERVIEW_CHAT_FINALIZABLE_SESSION_STATUSES = {"in_progress", "finalizing", "completed"}
INTERVIEW_CHAT_FOLLOWUP_SCORE_THRESHOLD = 78.0
INTERVIEW_CHAT_MIN_QUESTIONS = 5  # 最少5题
INTERVIEW_CHAT_MAX_QUESTIONS = 10  # 最多10题
INTERVIEW_CHAT_SESSION_CREATE_SCHEMA_FILENAME = "interview-chat-session-create.v1.schema.json"
INTERVIEW_CHAT_MESSAGE_SCHEMA_FILENAME = "interview-chat-message.v1.schema.json"
INTERVIEW_CHAT_SESSION_STATE_SCHEMA_FILENAME = "interview-chat-session-state.v1.schema.json"
INTERVIEW_CHAT_FINALIZE_SCHEMA_FILENAME = "interview-chat-finalize.v1.schema.json"
INTERVIEW_EXP_PIPELINE_PATH = (
    Path(__file__).resolve().parents[3] / "algorithms" / "recommendation" / "interview-exp" / "pipeline.py"
)
INTERVIEW_EXP_MOCK_DATA_PATH = (
    Path(__file__).resolve().parents[3] / "algorithms" / "recommendation" / "interview-exp" / "mock_data.py"
)

_INTERVIEW_EXP_PIPELINE_MODULE: Any | None = None
_INTERVIEW_EXP_PIPELINE_LOAD_ERROR: str | None = None
_JOB_REC_PIPELINE_MODULE: Any | None = None
_JOB_REC_PIPELINE_LOAD_ERROR: str | None = None
_ORCHESTRATOR_RUNNER: Any | None = None
_ORCHESTRATOR_LOAD_ERROR: str | None = None

app = FastAPI(title="Zhihang API Gateway", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

def _extract_bearer_token(authorization: str | None) -> str:
    if not authorization:
        raise HTTPException(status_code=401, detail="缺少登录凭证。")
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="登录凭证格式错误。")
    token = authorization[7:].strip()
    if not token:
        raise HTTPException(status_code=401, detail="缺少登录凭证。")
    return token


def _require_current_user(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    token = _extract_bearer_token(authorization)
    claims = verify_access_token(token)
    if claims is None:
        raise HTTPException(status_code=401, detail="登录状态无效，请重新登录。")

    user_id = claims.get("uid")
    if not isinstance(user_id, int):
        raise HTTPException(status_code=401, detail="登录状态无效，请重新登录。")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT user_id, username, phone, email, role_type, status FROM users WHERE user_id = %s LIMIT 1",
                (user_id,),
            )
            user = cur.fetchone()
            if not user:
                raise HTTPException(status_code=401, detail="登录状态无效，请重新登录。")
            if str(user.get("status", "")).lower() != "active":
                raise HTTPException(status_code=403, detail="账号状态异常，请联系管理员。")
    return user


@app.get("/api/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok", service="api-gateway")


@app.post("/api/auth/register", response_model=AuthResponse, status_code=201)
def register(payload: AuthRegisterRequest) -> AuthResponse:
    username = payload.username.strip()
    password = payload.password
    email = _normalize_optional_text(payload.email)
    phone = _normalize_optional_text(payload.phone)
    role_type = payload.role_type

    if len(username) < 3:
        raise HTTPException(status_code=400, detail="用户名至少 3 个字符。")
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="密码至少 6 位。")
    if not email and not phone:
        raise HTTPException(status_code=400, detail="注册时请至少填写邮箱或手机号。")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM users WHERE username = %s LIMIT 1", (username,))
            if cur.fetchone():
                raise HTTPException(status_code=409, detail="用户名已存在，请更换。")

            if email:
                cur.execute("SELECT 1 FROM users WHERE email = %s LIMIT 1", (email,))
                if cur.fetchone():
                    raise HTTPException(status_code=409, detail="邮箱已注册，请直接登录。")

            if phone:
                cur.execute("SELECT 1 FROM users WHERE phone = %s LIMIT 1", (phone,))
                if cur.fetchone():
                    raise HTTPException(status_code=409, detail="手机号已注册，请直接登录。")

            cur.execute(
                """
                INSERT INTO users (username, password, phone, email, role_type, status, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, 'active', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                RETURNING user_id
                """,
                (username, hash_password(password), phone, email, role_type),
            )
            inserted = cur.fetchone()
            if not inserted:
                raise HTTPException(status_code=500, detail="注册失败，请稍后重试。")

            user_id = int(inserted["user_id"])
            role_id = 2 if role_type == "job_seeker" else 3
            cur.execute(
                "INSERT INTO user_roles (user_id, role_id) VALUES (%s, %s) ON CONFLICT (user_id, role_id) DO NOTHING",
                (user_id, role_id),
            )
            conn.commit()

    user_info = {
        "user_id": user_id,
        "username": username,
        "phone": phone,
        "email": email,
        "role_type": role_type,
    }
    return _build_auth_response(user_info)


@app.post("/api/auth/login", response_model=AuthResponse)
def login(payload: AuthLoginRequest, request: Request) -> AuthResponse:
    account = payload.account.strip()
    if not account:
        raise HTTPException(status_code=400, detail="请输入账号。")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT user_id, username, password, phone, email, role_type, status
                FROM users
                WHERE username = %s OR email = %s OR phone = %s
                LIMIT 1
                """,
                (account, account, account),
            )
            user = cur.fetchone()
            if not user:
                raise HTTPException(status_code=401, detail="账号或密码错误。")
            if not verify_password(payload.password, str(user["password"])):
                raise HTTPException(status_code=401, detail="账号或密码错误。")
            if str(user.get("status", "")).lower() != "active":
                raise HTTPException(status_code=403, detail="账号状态异常，请联系管理员。")

            client_ip = request.client.host if request.client else None
            cur.execute(
                """
                UPDATE users
                SET last_login_ip = %s,
                    last_login_time = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
                """,
                (client_ip, int(user["user_id"])),
            )
            conn.commit()

    user_info = {
        "user_id": int(user["user_id"]),
        "username": str(user["username"]),
        "phone": user.get("phone"),
        "email": user.get("email"),
        "role_type": str(user["role_type"]),
    }
    return _build_auth_response(user_info)


@app.get("/api/auth/me", response_model=AuthUser)
def get_current_user(current_user: dict[str, Any] = Depends(_require_current_user)) -> AuthUser:
    return AuthUser(
        user_id=int(current_user["user_id"]),
        username=str(current_user["username"]),
        phone=current_user.get("phone"),
        email=current_user.get("email"),
        role_type=str(current_user["role_type"]),
    )


@app.post("/api/employment-agent/jobseeker/chat", response_model=JobseekerAgentResponse)
def chat_with_jobseeker_employment_agent(
    payload: JobseekerAgentRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobseekerAgentResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    return run_jobseeker_agent(payload, current_user)


@app.post("/api/employment-agent/hr/job-draft", response_model=HrJobDraftResponse)
def draft_hr_job_with_employment_agent(
    payload: HrJobDraftRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> HrJobDraftResponse:
    _require_roles(current_user, {"hr", "admin"})
    return build_hr_job_draft(payload, current_user)


@app.post("/api/employment-agent/hr/candidate-recommendations", response_model=HrCandidateRecommendResponse)
def recommend_hr_candidates_with_employment_agent(
    payload: HrCandidateRecommendRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> HrCandidateRecommendResponse:
    _require_roles(current_user, {"hr", "admin"})
    return recommend_hr_candidates(payload, current_user)


@app.post("/api/employment-agent/hr/chat", response_model=HrAgentChatResponse)
def chat_with_hr_agent(
    payload: HrAgentChatRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> HrAgentChatResponse:
    _require_roles(current_user, {"hr", "admin"})
    return run_hr_agent_chat(payload, current_user)


@app.get("/api/employment-agent/hr/company-profile", response_model=CompanyProfileSummary)
def get_hr_company_profile_with_employment_agent(
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> CompanyProfileSummary:
    _require_roles(current_user, {"hr", "admin"})
    return get_hr_company_profile(current_user)


@app.get("/api/employment-agent/admin/overview", response_model=EmploymentAgentAdminOverviewResponse)
def get_employment_agent_admin_overview(
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> EmploymentAgentAdminOverviewResponse:
    _require_roles(current_user, {"admin"})
    return get_admin_agent_overview()


def get_current_admin_user(current_user: dict[str, Any] = Depends(_require_current_user)) -> AuthUser:
    """获取当前管理员用户（需要admin角色）"""
    auth_user = AuthUser(
        user_id=int(current_user["user_id"]),
        username=str(current_user["username"]),
        phone=current_user.get("phone"),
        email=current_user.get("email"),
        role_type=str(current_user["role_type"]),
    )
    
    # 检查是否为admin角色
    if auth_user.role_type != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    return auth_user


def get_current_hr_user(current_user: dict[str, Any] = Depends(_require_current_user)) -> AuthUser:
    """获取当前HR用户（需要hr或admin角色）"""
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        auth_user = AuthUser(
            user_id=int(current_user["user_id"]),
            username=str(current_user["username"]),
            phone=current_user.get("phone"),
            email=current_user.get("email"),
            role_type=str(current_user["role_type"]),
        )
        
        logger.info(f"HR User check: user_id={auth_user.user_id}, role_type={auth_user.role_type}")
        
        # 检查是否为hr或admin角色
        if auth_user.role_type not in ["hr", "admin"]:
            raise HTTPException(status_code=403, detail=f"需要HR权限，当前角色: {auth_user.role_type}")
        
        return auth_user
    except Exception as e:
        logger.error(f"get_current_hr_user error: {type(e).__name__}: {str(e)}")
        logger.error(f"current_user data: {current_user}")
        raise


@app.post("/api/resume/parse", response_model=ResumeProfile)
async def parse_resume(file: UploadFile = File(...)) -> ResumeProfile:
    import logging
    logger = logging.getLogger(__name__)
    
    file_content = await file.read()
    if not file_content:
        raise HTTPException(status_code=400, detail="上传文件为空，请重新选择简历文件。")
    
    # 获取文件扩展名
    file_ext = os.path.splitext(file.filename or "")[1].lower()
    
    # 只对图片文件使用百度AI（PDF需要先转换为图片）
    # txt/docx等文本文件直接使用本地解析
    is_image = file_ext in ['.jpg', '.jpeg', '.png', '.bmp']
    is_pdf = file_ext == '.pdf'
    is_text = file_ext in ['.txt', '.docx', '.doc']
    
    try:
        # 图片文件 → 尝试使用百度AI智能结构化API
        if is_image:
            logger.info(f"检测到{file_ext}格式，尝试使用百度AI智能结构化解析")
            
            from app.paddle_service import PaddleClient
            paddle_client = PaddleClient()
            
            # 调用百度AI（传递二进制数据）
            ai_result = paddle_client.parse_resume(
                resume_text="",
                file_name=file.filename or "",
                image_data=file_content  # 关键：传递原始二进制数据
            )
            
            if ai_result:
                logger.info(f"✅ 百度AI智能结构化解析成功: {file.filename}")
                ai_result.updated_at = datetime.now().isoformat(timespec="seconds")
                return ai_result
            else:
                logger.info("⚠️  百度AI解析失败，降级到本地规则解析")
                # 对于图片文件，如果百度AI失败，创建一个空的profile让用户手动填写
                profile = ResumeProfile(
                    name="",
                    phone="",
                    email="",
                    city="",
                    target_role="",
                    target_salary="",
                    skills=[],
                    educations=[],
                    projects=[],
                    raw_text="",
                    source_file_name=file.filename or ""
                )
                profile.updated_at = datetime.now().isoformat(timespec="seconds")
                return profile
        
        # PDF或文本文件 → 使用本地解析
        if is_pdf:
            logger.info(f"检测到{file_ext}格式（PDF），使用本地规则解析（TODO: 集成PDF转图片）")
        elif is_text:
            logger.info(f"检测到{file_ext}格式，使用本地规则解析")
        
        extracted_text = extract_resume_text(
            file_content,
            source_file_name=file.filename or "",
            content_type=file.content_type,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as e:
        logger.error(f"❌ 简历解析失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"解析失败: {str(e)}") from e

    profile = parse_resume_text(extracted_text, source_file_name=file.filename or "")
    profile.updated_at = datetime.now().isoformat(timespec="seconds")
    return profile


@app.post("/api/resume/profile", response_model=SaveProfileResponse)
def save_profile(
    profile: ResumeProfile,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> SaveProfileResponse:
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"[DEBUG] 收到保存请求，当前用户: {current_user}")
        _require_roles(current_user, {"job_seeker", "admin"})
        user_id = int(current_user["user_id"])
        logger.info(f"[DEBUG] 提取user_id: {user_id}")
        profile.updated_at = datetime.now().isoformat(timespec="seconds")

        logger.info(f"[DEBUG] 开始序列化数据...")
        parsed_data_json = json.dumps(profile.model_dump(mode="json"), ensure_ascii=False)
        education_json = json.dumps([item.model_dump(mode="json") for item in profile.educations], ensure_ascii=False)
        projects_json = json.dumps([item.model_dump(mode="json") for item in profile.projects], ensure_ascii=False)
        skills_json = json.dumps(profile.skills, ensure_ascii=False)
        salary_min, salary_max = _extract_salary_range(profile.target_salary)
        file_name = _normalize_optional_text(profile.source_file_name) or "在线画像简历"
        user_vector_json = json.dumps(
            {
                "skills": profile.skills,
                "target_role": profile.target_role,
                "city": profile.city,
            },
            ensure_ascii=False,
        )
        
        logger.info(f"[DEBUG] 开始保存用户 {user_id} 的简历画像")
        logger.info(f"[DEBUG] 准备数据库连接...")

        with get_db_connection() as conn:
            logger.info(f"[DEBUG] 数据库连接成功")
            with conn.cursor() as cur:
                logger.info(f"[DEBUG] 开始获取技能目录...")
                skill_catalog = _fetch_skill_catalog(cur)
                logger.info(f"[DEBUG] 开始评估简历能力...")
                ability_evaluation = evaluate_resume_profile(
                    profile,
                    user_id=user_id,
                    skill_catalog=skill_catalog,
                )
                logger.info(f"[DEBUG] 开始查询现有简历记录...")
                
                # 获取下一个版本号（每次都创建新版本）
                cur.execute("SELECT COALESCE(MAX(version), 0) + 1 AS next_version FROM resumes WHERE user_id = %s", (user_id,))
                next_version = int(cur.fetchone()["next_version"])
                logger.info(f"[DEBUG] 准备创建新版本简历，version={next_version}")
                
                # 插入新的简历记录（不更新旧记录）
                cur.execute(
                    """
                    INSERT INTO resumes (
                        user_id, version, file_name, is_default, parsed_data, created_at, updated_at
                    )
                    VALUES (%s, %s, %s, TRUE, %s::jsonb, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    RETURNING resume_id
                    """,
                    (user_id, next_version, file_name, parsed_data_json),
                )
                created_resume = cur.fetchone()
                if not created_resume:
                    raise HTTPException(status_code=500, detail="保存简历失败，请稍后重试。")
                resume_id = int(created_resume["resume_id"])
                logger.info(f"[DEBUG] 新简历创建成功，resume_id={resume_id}, version={next_version}")
                
                # 将其他简历设为非默认
                logger.info(f"[DEBUG] 将其他简历设为非默认...")
                cur.execute(
                    "UPDATE resumes SET is_default = FALSE WHERE user_id = %s AND resume_id <> %s AND deleted_at IS NULL",
                    (user_id, resume_id),
                )

                logger.info(f"[DEBUG] 开始插入resume_parsed记录...")
                cur.execute(
                    """
                    INSERT INTO resume_parsed (
                        resume_id, name, phone, email, education, work_experience, skills, projects, certifications, parse_time
                    )
                    VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb, %s::jsonb, %s::jsonb, %s::jsonb, CURRENT_TIMESTAMP)
                    """,
                    (
                        resume_id,
                        _normalize_optional_text(profile.name),
                        _normalize_optional_text(profile.phone),
                        _normalize_optional_text(profile.email),
                        education_json,
                        "[]",
                        skills_json,
                        projects_json,
                        "[]",
                    ),
                )
                logger.info(f"[DEBUG] resume_parsed插入成功")

                logger.info(f"[DEBUG] 提交事务...")
                conn.commit()
                logger.info(f"[DEBUG] 事务提交成功")
                
        logger.info(f"✅ 用户 {user_id} 的简历画像保存成功，resume_id={resume_id}")
        return SaveProfileResponse(message="画像保存成功")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ 保存简历画像失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"保存失败: {str(e)}") from e


@app.post("/api/profile/ability/evaluate", response_model=AbilityEvaluationResponse)
def evaluate_current_profile_ability(
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> AbilityEvaluationResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            profile = _load_latest_resume_profile(cur, user_id)
            if profile is None:
                raise HTTPException(status_code=404, detail="暂无可评估的简历画像，请先上传或保存简历。")
            ability_evaluation = evaluate_resume_profile(
                profile,
                user_id=user_id,
                skill_catalog=_fetch_skill_catalog(cur),
            )
            _save_ability_evaluation(cur, user_id, profile, ability_evaluation)
            conn.commit()
    return ability_evaluation


@app.post("/api/profile/ability/evaluate-preview", response_model=AbilityEvaluationResponse)
def preview_profile_ability(profile: ResumeProfile) -> AbilityEvaluationResponse:
    return evaluate_resume_profile(profile)


@app.post("/api/profile/ability/evaluate-and-save", response_model=AbilityEvaluationResponse)
def evaluate_profile_ability_and_save(
    profile: ResumeProfile,
    user_id: int = Query(..., ge=1, description="要写入能力画像的求职者用户 ID"),
) -> AbilityEvaluationResponse:
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            _ensure_user_exists(cur, user_id)
            ability_evaluation = evaluate_resume_profile(
                profile,
                user_id=user_id,
                skill_catalog=_fetch_skill_catalog(cur),
            )
            _save_ability_radar_and_skill_masteries(cur, user_id, ability_evaluation)
            conn.commit()
    return ability_evaluation


@app.get("/api/profile/ability/latest", response_model=Optional[AbilityEvaluationResponse])
def get_latest_profile_ability(
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> AbilityEvaluationResponse | None:
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            return _load_latest_ability_evaluation(cur, user_id)


@app.get("/api/resume/profile/latest", response_model=Optional[ResumeProfile])
def get_latest_profile(current_user: dict[str, Any] = Depends(_require_current_user)) -> ResumeProfile | None:
    user_id = int(current_user["user_id"])
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            return _load_latest_resume_profile(cur, user_id)


@app.get("/api/resume/list", response_model=ResumeListResponse)
def list_resumes(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> ResumeListResponse:
    user_id = int(current_user["user_id"])
    offset = (page - 1) * page_size

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(1) AS total FROM resumes WHERE user_id = %s AND deleted_at IS NULL",
                (user_id,),
            )
            total = int(cur.fetchone()["total"])
            cur.execute(
                """
                SELECT resume_id, version, file_name, file_url, is_default, created_at, updated_at
                FROM resumes
                WHERE user_id = %s
                  AND deleted_at IS NULL
                ORDER BY is_default DESC, updated_at DESC
                LIMIT %s OFFSET %s
                """,
                (user_id, page_size, offset),
            )
            rows = cur.fetchall()

    items = [_build_resume_item(row) for row in rows]
    return ResumeListResponse(items=items, page=page, page_size=page_size, total=total)


@app.post("/api/jobs/{job_id}/match", response_model=JobMatchResponse)
def analyze_job_match(
    job_id: int,
    request: JobMatchRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobMatchResponse:
    """分析当前用户简历与指定岗位的匹配度"""
    user_id = int(current_user["user_id"])
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            # 获取岗位信息
            cur.execute(
                """
                SELECT j.job_id, j.title, c.name AS company_name, j.city, 
                       j.salary_min, j.salary_max, j.requirements, j.description
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE j.job_id = %s AND j.deleted_at IS NULL
                """,
                (job_id,),
            )
            job_row = cur.fetchone()
            
            if not job_row:
                raise HTTPException(status_code=404, detail="岗位不存在")
            
            # 提取岗位要求中的技能（简单关键词提取）
            requirements_text = job_row.get("requirements", "") or ""
            description_text = job_row.get("description", "") or ""
            full_text = f"{requirements_text} {description_text}".lower()
            
            # 常见技术技能关键词
            common_skills = [
                "python", "java", "javascript", "typescript", "go", "c++", "c#",
                "react", "vue", "angular", "django", "flask", "spring", "node.js",
                "mysql", "postgresql", "mongodb", "redis", "docker", "kubernetes",
                "aws", "azure", "gcp", "linux", "git", "machine learning", "ai"
            ]
            
            required_skills = [skill for skill in common_skills if skill in full_text]
            
            # 获取用户最新简历的技能
            latest_profile = _load_latest_resume_profile(cur, user_id)
            user_skills = latest_profile.skills if latest_profile else []
            
            # 计算匹配度
            matched_skills = [s for s in user_skills if s.lower() in required_skills]
            missing_skills = [s for s in required_skills if s.lower() not in [us.lower() for us in user_skills]]
            
            # 技能匹配分数
            if required_skills:
                match_skill_score = len(matched_skills) / len(required_skills) * 100
            else:
                match_skill_score = 50.0  # 没有明确要求时给中等分
            
            # 城市匹配
            job_city = job_row.get("city", "")
            user_city = request.user_city or (latest_profile.city if latest_profile else "")
            match_city_score = 100.0 if (not job_city or not user_city or job_city == user_city) else 0.0
            
            # 薪资匹配
            salary_expect = request.user_salary_expect
            salary_min = job_row.get("salary_min")
            salary_max = job_row.get("salary_max")
            
            if salary_expect and salary_min and salary_max:
                if salary_expect >= salary_min and salary_expect <= salary_max:
                    match_salary_score = 100.0
                elif salary_expect < salary_min:
                    match_salary_score = max(0, 100 - (salary_min - salary_expect) / salary_min * 100)
                else:
                    match_salary_score = max(0, 100 - (salary_expect - salary_max) / salary_max * 100)
            else:
                match_salary_score = 50.0
            
            # 综合匹配分数（技能权重60%，城市20%，薪资20%）
            match_score = int(match_skill_score * 0.6 + match_city_score * 0.2 + match_salary_score * 0.2)
            
            # 生成匹配总结
            highlights = []
            gaps = []
            
            if matched_skills:
                highlights.append(f"匹配{len(matched_skills)}项关键技能：{', '.join(matched_skills[:3])}")
            if missing_skills:
                gaps.append(f"缺少{len(missing_skills)}项技能：{', '.join(missing_skills[:3])}")
            if match_city_score == 100:
                highlights.append("工作地点匹配")
            elif match_city_score == 0 and job_city:
                gaps.append(f"工作地点不匹配（期望{user_city}，岗位要求{job_city}）")
            
            match_summary = f"综合匹配度{match_score}%。"
            if highlights:
                match_summary += "优势：" + "；".join(highlights) + "。"
            if gaps:
                match_summary += "待提升：" + "；".join(gaps)
            
            return JobMatchResponse(
                job_id=str(job_id),
                job_title=job_row.get("title", ""),
                company=job_row.get("company_name", ""),
                city=job_row.get("city"),
                salary_min=salary_min,
                salary_max=salary_max,
                required_skills=required_skills,
                match_score=match_score,
                match_skill_score=round(match_skill_score, 1),
                match_edu_score=50.0,  # 简化处理
                match_city_score=round(match_city_score, 1),
                match_salary_score=round(match_salary_score, 1),
                match_summary=match_summary,
                match_skills=matched_skills,
                match_missing=missing_skills,
                match_extra=[],
                match_highlights=highlights,
                match_gaps=gaps,
            )


@app.post("/api/jobs/{job_id}/similar", response_model=JobSimilarResponse)
def get_similar_jobs(
    job_id: int,
    request: JobSimilarRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobSimilarResponse:
    """获取与指定岗位相似的其他岗位"""
    top_n = min(request.top_n, 20)
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            # 获取参考岗位信息
            cur.execute(
                """
                SELECT j.job_id, j.title, c.name AS company_name, j.city, 
                       j.category, j.requirements, j.description
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE j.job_id = %s AND j.deleted_at IS NULL AND j.status = 'published'
                """,
                (job_id,),
            )
            ref_job = cur.fetchone()
            
            if not ref_job:
                raise HTTPException(status_code=404, detail="岗位不存在")
            
            # 提取参考岗位的特征
            ref_category = ref_job.get("category", "")
            ref_requirements = (ref_job.get("requirements", "") or "").lower()
            ref_description = (ref_job.get("description", "") or "").lower()
            
            # 查找相似岗位（同类别、要求相似）
            query_conditions = ["j.deleted_at IS NULL", "j.status = 'published'"]
            params: list[Any] = []
            
            if ref_category:
                query_conditions.append("j.category = %s")
                params.append(ref_category)
            
            if request.exclude_job_id:
                query_conditions.append("j.job_id != %s")
                params.append(request.exclude_job_id)
            
            where_clause = " AND ".join(query_conditions)
            
            cur.execute(
                f"""
                SELECT j.job_id, j.title, c.name AS company_name, j.city,
                       j.salary_min, j.salary_max, j.requirements, j.description,
                       j.category
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE {where_clause}
                ORDER BY j.publish_time DESC
                LIMIT 50
                """,
                tuple(params),
            )
            
            candidates = cur.fetchall()
            
            # 计算相似度并排序
            similar_jobs = []
            for candidate in candidates:
                cand_requirements = (candidate.get("requirements", "") or "").lower()
                cand_description = (candidate.get("description", "") or "").lower()
                
                # 简单的文本相似度计算（基于共同关键词）
                common_skills_count = 0
                for skill in ["python", "java", "javascript", "react", "vue", "mysql", "docker"]:
                    if skill in ref_requirements and skill in cand_requirements:
                        common_skills_count += 1
                
                # 基础相似度：同类别+50%，每多一个共同技能+10%
                similarity = 50.0 + min(common_skills_count * 10, 50)
                
                # 提取技能
                cand_full_text = f"{cand_requirements} {cand_description}"
                common_skills_list = [
                    "python", "java", "javascript", "typescript", "go", "react", "vue",
                    "mysql", "postgresql", "docker", "kubernetes"
                ]
                required_skills = [s for s in common_skills_list if s in cand_full_text]
                
                similar_jobs.append(JobSimilarItem(
                    job_id=int(candidate["job_id"]),
                    title=candidate.get("title", ""),
                    company_name=candidate.get("company_name", ""),
                    city=candidate.get("city"),
                    salary_min=candidate.get("salary_min"),
                    salary_max=candidate.get("salary_max"),
                    similarity_score=round(similarity, 1),
                    common_skills=required_skills,
                ))
            
            # 按相似度排序并取前N个
            similar_jobs.sort(key=lambda x: x.similarity_score, reverse=True)
            similar_jobs = similar_jobs[:top_n]
            
            return JobSimilarResponse(
                source_job_id=int(ref_job["job_id"]),
                similar_jobs=similar_jobs,
                total=len(similar_jobs),
            )


@app.get("/api/resume/{resume_id}", response_model=ResumeDetailResponse)
def get_resume_detail(
    resume_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ResumeDetailResponse:
    user_id = int(current_user["user_id"])
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT r.resume_id, r.version, r.file_name, r.file_url, r.is_default, r.created_at, r.updated_at,
                       rp.name, rp.phone, rp.email, rp.city, rp.target_role, rp.target_salary,
                       rp.education as educations, rp.work_experience, rp.skills, rp.projects, rp.raw_text
                FROM resumes r
                LEFT JOIN resume_parsed rp ON r.resume_id = rp.resume_id
                WHERE r.resume_id = %s
                  AND r.user_id = %s
                  AND r.deleted_at IS NULL
                LIMIT 1
                """,
                (resume_id, user_id),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="简历不存在。")
    return ResumeDetailResponse(
        resume=_build_resume_item(row),
        profile=_resume_profile_from_json(dict(row)),
    )


@app.patch("/api/resume/{resume_id}/default", response_model=ActionMessageResponse)
def set_resume_default(
    resume_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ActionMessageResponse:
    user_id = int(current_user["user_id"])
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM resumes WHERE resume_id = %s AND user_id = %s AND deleted_at IS NULL LIMIT 1",
                (resume_id, user_id),
            )
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="简历不存在。")
            cur.execute(
                "UPDATE resumes SET is_default = FALSE, updated_at = CURRENT_TIMESTAMP WHERE user_id = %s AND deleted_at IS NULL",
                (user_id,),
            )
            cur.execute(
                "UPDATE resumes SET is_default = TRUE, updated_at = CURRENT_TIMESTAMP WHERE resume_id = %s AND user_id = %s",
                (resume_id, user_id),
            )
            conn.commit()
    return ActionMessageResponse(message="默认简历已更新")


@app.get("/api/profile/me", response_model=ProfileMeResponse)
def get_profile_me(current_user: dict[str, Any] = Depends(_require_current_user)) -> ProfileMeResponse:
    user_id = int(current_user["user_id"])
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT real_name, gender, birth_date, current_status, desired_job_title, desired_city, mbti_type, holland_code,
                       salary_expectation_min, salary_expectation_max, updated_at
                FROM job_seeker_profiles
                WHERE user_id = %s
                LIMIT 1
                """,
                (user_id,),
            )
            profile_row = cur.fetchone()
            latest_resume = _load_latest_resume_profile(cur, user_id)

    return ProfileMeResponse(
        user=AuthUser(
            user_id=user_id,
            username=str(current_user["username"]),
            phone=current_user.get("phone"),
            email=current_user.get("email"),
            role_type=str(current_user["role_type"]),
        ),
        real_name=profile_row.get("real_name") if profile_row else None,
        gender=profile_row.get("gender") if profile_row else None,
        birth_date=_to_iso_datetime(profile_row.get("birth_date")) if profile_row else None,
        current_status=profile_row.get("current_status") if profile_row else None,
        desired_job_title=profile_row.get("desired_job_title") if profile_row else None,
        desired_city=profile_row.get("desired_city") if profile_row else None,
        mbti_type=profile_row.get("mbti_type") if profile_row else None,
        holland_code=profile_row.get("holland_code") if profile_row else None,
        salary_expectation_min=profile_row.get("salary_expectation_min") if profile_row else None,
        salary_expectation_max=profile_row.get("salary_expectation_max") if profile_row else None,
        latest_resume=latest_resume,
        updated_at=_to_iso_datetime(profile_row.get("updated_at")) if profile_row else None,
    )


@app.post("/api/profile/update", response_model=ProfileMeResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ProfileMeResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return get_profile_me(current_user)

    if "salary_expectation_min" in updates and "salary_expectation_max" in updates:
        if updates["salary_expectation_min"] is not None and updates["salary_expectation_max"] is not None:
            if int(updates["salary_expectation_min"]) > int(updates["salary_expectation_max"]):
                raise HTTPException(status_code=400, detail="期望薪资最小值不能大于最大值。")

    columns = {
        "real_name": "real_name",
        "gender": "gender",
        "birth_date": "birth_date",
        "current_status": "current_status",
        "desired_job_title": "desired_job_title",
        "desired_city": "desired_city",
        "mbti_type": "mbti_type",
        "holland_code": "holland_code",
        "salary_expectation_min": "salary_expectation_min",
        "salary_expectation_max": "salary_expectation_max",
    }

    normalized_updates: dict[str, Any] = {}
    for key, value in updates.items():
        column = columns.get(key)
        if not column:
            continue
        if isinstance(value, str):
            value = _normalize_optional_text(value)
        normalized_updates[column] = value

    if not normalized_updates:
        return get_profile_me(current_user)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM job_seeker_profiles WHERE user_id = %s LIMIT 1", (user_id,))
            exists = cur.fetchone() is not None

            if exists:
                set_fragments = [f"{column} = %s" for column in normalized_updates]
                params = [normalized_updates[column] for column in normalized_updates]
                set_fragments.append("updated_at = CURRENT_TIMESTAMP")
                cur.execute(
                    f"UPDATE job_seeker_profiles SET {', '.join(set_fragments)} WHERE user_id = %s",
                    tuple([*params, user_id]),
                )
            else:
                insert_columns = ["user_id", *normalized_updates.keys(), "created_at", "updated_at"]
                placeholders = ["%s"] * (len(normalized_updates) + 1)
                cur.execute(
                    f"""
                    INSERT INTO job_seeker_profiles ({', '.join(insert_columns)})
                    VALUES ({', '.join(placeholders)}, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    """,
                    tuple([user_id, *normalized_updates.values()]),
                )
            conn.commit()

    return get_profile_me(current_user)


@app.get("/api/dashboard/jobseeker", response_model=JobseekerDashboardResponse)
def get_jobseeker_dashboard(current_user: dict[str, Any] = Depends(_require_current_user)) -> JobseekerDashboardResponse:
    _require_roles(current_user, {"job_seeker"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(1) AS total FROM applications WHERE user_id = %s AND deleted_at IS NULL", (user_id,))
            total_applied = int(cur.fetchone()["total"])
            cur.execute(
                "SELECT COUNT(1) AS total FROM applications WHERE user_id = %s AND deleted_at IS NULL AND status = 'interview'",
                (user_id,),
            )
            interview_count = int(cur.fetchone()["total"])
            cur.execute(
                "SELECT COUNT(1) AS total FROM applications WHERE user_id = %s AND deleted_at IS NULL AND status = 'offer'",
                (user_id,),
            )
            offer_count = int(cur.fetchone()["total"])
            cur.execute(
                "SELECT COUNT(1) AS total FROM applications WHERE user_id = %s AND deleted_at IS NULL AND status = 'hired'",
                (user_id,),
            )
            hired_count = int(cur.fetchone()["total"])
            cur.execute("SELECT COUNT(1) AS total FROM user_notifications WHERE user_id = %s AND is_read = FALSE", (user_id,))
            unread_notifications = int(cur.fetchone()["total"])
            cur.execute(
                "SELECT COUNT(1) AS total FROM user_todo_items WHERE user_id = %s AND status = 'pending'",
                (user_id,),
            )
            pending_todos = int(cur.fetchone()["total"])

            cur.execute(
                """
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       CASE WHEN jf.favorite_id IS NULL THEN FALSE ELSE TRUE END AS is_favorited
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                LEFT JOIN job_favorites jf ON jf.job_id = j.job_id AND jf.user_id = %s
                WHERE j.deleted_at IS NULL
                  AND j.status = 'published'
                ORDER BY COALESCE(j.publish_time, j.created_at) DESC
                LIMIT 8
                """,
                (user_id,),
            )
            recommended_rows = cur.fetchall()

            cur.execute(
                """
                SELECT a.application_id, a.job_id, j.title AS job_title, c.name AS company_name,
                       a.resume_id, a.status, a.match_score, a.cover_letter, a.applied_time, a.last_update
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE a.user_id = %s
                  AND a.deleted_at IS NULL
                ORDER BY a.applied_time DESC
                LIMIT 8
                """,
                (user_id,),
            )
            application_rows = cur.fetchall()

            cur.execute(
                """
                SELECT announcement_id, title, content, publish_time
                FROM system_announcements
                WHERE status = 'published'
                  AND target_role IN ('all', 'job_seeker')
                  AND (publish_time IS NULL OR publish_time <= CURRENT_TIMESTAMP)
                ORDER BY COALESCE(publish_time, created_at) DESC
                LIMIT 5
                """
            )
            announcement_rows = cur.fetchall()

    metrics = [
        DashboardMetricItem(key="applied_total", label="累计投递", value=str(total_applied)),
        DashboardMetricItem(key="interviewing", label="面试中", value=str(interview_count)),
        DashboardMetricItem(key="offers", label="已获Offer", value=str(offer_count)),
        DashboardMetricItem(key="hired", label="已入职", value=str(hired_count)),
    ]
    return JobseekerDashboardResponse(
        metrics=metrics,
        recommended_jobs=[_build_job_item(row) for row in recommended_rows],
        recent_applications=[_build_application_item(row) for row in application_rows],
        announcements=[_build_announcement_item(row) for row in announcement_rows],
        unread_notifications=unread_notifications,
        pending_todos=pending_todos,
    )

@app.post("/api/interview-exp/recommend", response_model=InterviewExpRecommendResponse)
def recommend_interview_exp(
    payload: InterviewExpRecommendRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewExpRecommendResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            profile_context = _load_jobseeker_recommendation_context(cur, user_id)

    target_job_title = (
        _normalize_optional_text(payload.target_job_title)
        or profile_context["desired_job_title"]
        or profile_context["resume_target_role"]
    )
    if not target_job_title:
        raise HTTPException(
            status_code=400,
            detail="请先在个人画像中完善目标岗位，或在请求中传入 target_job_title。",
        )

    target_job_tags = _normalize_text_list(payload.target_job_tags)
    user_skills = _normalize_text_list(payload.user_skills) or profile_context["resume_skills"]
    weakness_dimensions = _normalize_dimension_list(payload.weakness_dimensions)
    dimension_gap_scores = _normalize_dimension_gap_scores(payload.dimension_gap_scores)
    exclude_exp_ids = _normalize_text_list(payload.exclude_exp_ids)
    request_contract_payload = {
        "user_id": str(user_id),
        "target_job_title": target_job_title,
        "target_job_tags": target_job_tags,
        "weakness_dimensions": weakness_dimensions,
        "user_skills": user_skills,
        "exclude_exp_ids": exclude_exp_ids,
        "top_n": payload.top_n,
        "include_debug": payload.include_debug,
    }
    if dimension_gap_scores is not None:
        request_contract_payload["dimension_gap_scores"] = dimension_gap_scores
    try:
        validate_with_schema(request_contract_payload, "interview-exp-recommend-request.v1.schema.json")
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=f"面经推荐请求不符合契约：{exc}") from exc

    recommender_module = _load_interview_exp_pipeline_module()
    if recommender_module is None:
        if _INTERVIEW_EXP_PIPELINE_LOAD_ERROR:
            raise HTTPException(status_code=503, detail=f"面经推荐引擎加载失败：{_INTERVIEW_EXP_PIPELINE_LOAD_ERROR}")
        raise HTTPException(status_code=503, detail="面经推荐引擎暂不可用，请稍后重试。")

    try:
        items, stats = recommender_module.recommend_interview_experiences(
            user_id=str(user_id),
            target_job_title=target_job_title,
            target_job_tags=target_job_tags,
            weakness_dimensions=weakness_dimensions,
            dimension_gap_scores=dimension_gap_scores,
            user_skills=user_skills,
            top_n=payload.top_n,
            exclude_exp_ids=exclude_exp_ids,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"面经推荐服务异常：{exc}") from exc

    if not payload.include_debug:
        for item in items:
            item.pop("score_breakdown", None)

    normalized_stats = {
        "candidate_count": int(stats.get("candidate_count", len(items))),
        "returned_count": int(stats.get("returned_count", len(items))),
        "requested_top_n": int(stats.get("requested_top_n", payload.top_n)),
        "used_fallback": int(stats.get("used_fallback", 0)),
        "exclude_count": int(stats.get("exclude_count", len(exclude_exp_ids))),
        "average_score": float(stats.get("average_score", 0.0)),
    }
    request_id = str(uuid4())
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    validated_items = [InterviewExpRecommendationItem.model_validate(item) for item in items]
    validated_stats = InterviewExpRecommendStats.model_validate(normalized_stats)
    response_contract_payload = {
        "request_id": request_id,
        "generated_at": generated_at,
        "items": [item.model_dump(mode="json", exclude_none=True) for item in validated_items],
        "stats": validated_stats.model_dump(mode="json", exclude_none=True),
    }
    try:
        validate_with_schema(response_contract_payload, "interview-exp-recommend-response.v1.schema.json")
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"面经推荐输出不符合契约：{exc}") from exc

    return InterviewExpRecommendResponse(
        request_id=request_id,
        generated_at=generated_at,
        target_job_title=target_job_title,
        items=validated_items,
        stats=validated_stats,
    )


# ══════════════════════ 岗位推荐引擎 ══════════════════════

JOB_REC_PIPELINE_PATH = (
    Path(__file__).resolve().parents[3] / "algorithms" / "recommendation" / "job" / "pipeline.py"
)


def _load_job_rec_context(user_id: int):
    """从用户画像 + 数据库加载推荐上下文"""
    import sys
    # 确保 job/ 目录在 sys.path 中，使 pipeline 内部 import 正常
    _job_dir = str((Path(__file__).resolve().parents[3] / "algorithms" / "recommendation" / "job").resolve())
    if _job_dir not in sys.path:
        sys.path.insert(0, _job_dir)

    profile_context: dict[str, Any] = {"skills": [], "education": "本科", "city": None, "salary_expect": None}
    try:
        from algorithms.recommendation.job.db_data import get_user_profile_from_db, get_jobs_from_db
        from algorithms.recommendation.job.embedding import build_vectorizer, skills_to_vector, build_job_vectors

        profile = get_user_profile_from_db(user_id)
        profile_context = {
            "skills": profile.get("skills", []),
            "education": profile.get("education", "本科"),
            "city": profile.get("city"),
            "salary_expect": profile.get("salary_expect"),
        }
        jobs = get_jobs_from_db()

        all_texts = []
        for j in jobs:
            if j.get("required_skills"):
                all_texts.append(" ".join(j["required_skills"]))
        if profile_context["skills"]:
            all_texts.append(" ".join(profile_context["skills"]))
        vec = build_vectorizer(all_texts) if all_texts else None
        user_vector = skills_to_vector(profile_context["skills"], vec) if vec and profile_context["skills"] else None
        job_vectors = build_job_vectors(jobs, vec) if vec else {}
        return jobs, user_vector, job_vectors, profile_context
    except Exception as e:
        import traceback
        traceback.print_exc()
        return [], None, {}, profile_context


def _load_applications_matrix(user_ids: list[int] | None = None) -> dict[str, list[str]]:
    """从 applications 构建用户-岗位交互矩阵"""
    try:
        from algorithms.recommendation.job.db_data import get_user_item_matrix_from_db
        return get_user_item_matrix_from_db(user_ids)
    except Exception:
        return {}


# ─── /api/jobs/recommend ───

@app.post("/api/jobs/recommend", response_model=JobRecommendResponse)
def job_recommend(
    payload: JobRecommendRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobRecommendResponse:
    """首页智能推荐：全链路（召回→粗排→精排→重排→解释）"""
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])

    jobs, user_vec, job_vecs, profile = _load_job_rec_context(user_id)
    user_skills = payload.user_skills or profile.get("skills", [])
    user_edu = payload.user_education or profile.get("education", "本科")
    user_city = payload.user_city or profile.get("city")
    user_salary = payload.user_salary_expect or profile.get("salary_expect")
    top_n = payload.top_n

    matrix = _load_applications_matrix()

    if not jobs:
        raise HTTPException(status_code=503, detail="岗位数据加载失败，请稍后重试")

    try:
        from algorithms.recommendation.job.pipeline import (
            recall_phase, coarse_rank_phase, fine_rank_phase,
            re_rank_phase, explain_phase,
        )
        import numpy as np

        user_vec_np = np.array(user_vec, dtype=np.float32) if user_vec is not None else np.zeros(128, dtype=np.float32)
        candidates, stats = recall_phase(
            user_skills=user_skills, user_id=str(user_id),
            user_item_matrix=matrix, jobs=jobs,
            user_vector=user_vec_np, job_vectors=job_vecs,
            user_education=user_edu, user_city=user_city,
            user_salary_expect=user_salary,
        )
        coarse = coarse_rank_phase(candidates, top_n=200)
        fine = fine_rank_phase(coarse, top_n=top_n)
        reranked = re_rank_phase(fine, user_skills, user_edu, user_city)
        explained = explain_phase(reranked, user_skills, user_edu, user_city, user_salary)

        return JobRecommendResponse(
            candidates=[JobRecommendCandidate(**j) for j in explained],
            stats=stats,
            recall_count=len(candidates),
            coarse_count=len(coarse),
            fine_count=len(fine),
            rerank_count=len(reranked),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"推荐引擎异常：{exc}")


# ─── /api/jobs/{job_id}/match ───

@app.post("/api/jobs/{job_id}/match", response_model=JobMatchResponse)
def job_match(
    job_id: str,
    payload: JobMatchRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobMatchResponse:
    """单岗位匹配度分析"""
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])

    _, _, _, profile = _load_job_rec_context(user_id)
    user_skills = payload.user_skills or profile.get("skills", [])
    user_edu = payload.user_education or profile.get("education", "本科")
    user_city = payload.user_city or profile.get("city")
    user_salary = payload.user_salary_expect or profile.get("salary_expect")

    # 查岗位
    try:
        from algorithms.recommendation.job.db_data import get_jobs_from_db
        jobs = get_jobs_from_db()
    except Exception:
        jobs = []

    target_job = None
    for j in jobs:
        if j["id"] == job_id:
            target_job = j
            break

    if target_job is None:
        raise HTTPException(status_code=404, detail=f"岗位不存在: {job_id}")

    try:
        from algorithms.recommendation.job.ranking.match_explain import calculate_match

        detail = calculate_match(target_job, user_skills, user_edu, user_city, user_salary)
        return JobMatchResponse(
            job_id=job_id,
            job_title=target_job.get("title", ""),
            company=target_job.get("company", ""),
            city=target_job.get("city"),
            salary_min=target_job.get("salary_min"),
            salary_max=target_job.get("salary_max"),
            required_skills=target_job.get("required_skills", []),
            required_education=target_job.get("required_education", ""),
            match_score=int(detail.overall),
            match_skill_score=detail.skill_score,
            match_edu_score=detail.edu_score,
            match_city_score=detail.city_score,
            match_salary_score=detail.salary_score,
            match_summary=detail.summary,
            match_skills=detail.matched_skills,
            match_missing=detail.missing_skills,
            match_extra=detail.extra_skills,
            match_highlights=detail.highlights,
            match_gaps=detail.gaps,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"匹配分析异常：{exc}")


# ─── 旧的向量相似推荐API已移除，使用728行的基于数据库的简单实现 ──


@app.post("/api/agents/interview-workflow", response_model=InterviewWorkflowResponse)
def run_interview_workflow(
    payload: InterviewWorkflowRequest,
    request: Request,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewWorkflowResponse:
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 80)
    logger.info("[API Gateway] ===== 收到智能体闭环请求 =====")
    logger.info(f"[API Gateway] user_id: {current_user['user_id']}")
    logger.info(f"[API Gateway] target_job_title: {payload.target_job_title}")
    logger.info(f"[API Gateway] request_id: {payload.request_id}")
    
    _require_roles(current_user, {"job_seeker", "admin"})
    target_job_title = _normalize_optional_text(payload.target_job_title)
    if not target_job_title:
        logger.error("[API Gateway] target_job_title 为空")
        raise HTTPException(status_code=400, detail="target_job_title 不能为空。")

    logger.info("[API Gateway] 正在加载智能体编排器...")
    orchestrator_runner = _load_orchestrator_runner()
    if orchestrator_runner is None:
        logger.error(f"[API Gateway] 智能体编排器加载失败: {_ORCHESTRATOR_LOAD_ERROR}")
        if _ORCHESTRATOR_LOAD_ERROR:
            raise HTTPException(status_code=503, detail=f"智能体编排器加载失败：{_ORCHESTRATOR_LOAD_ERROR}")
        raise HTTPException(status_code=503, detail="智能体编排器暂不可用，请稍后重试。")
    
    logger.info("[API Gateway] 智能体编排器加载成功")

    request_payload: dict[str, str] = {
        "user_id": str(current_user["user_id"]),
        "target_job_title": target_job_title,
    }
    normalized_request_id = _normalize_optional_text(payload.request_id)
    if normalized_request_id:
        request_payload["request_id"] = normalized_request_id
    
    logger.info(f"[API Gateway] 准备调用智能体, payload: {request_payload}")

    try:
        logger.info("[API Gateway] 开始执行智能体编排...")
        result = orchestrator_runner(request_payload)
        logger.info(f"[API Gateway] 智能体执行完成, 结果类型: {type(result)}")
        if isinstance(result, dict):
            logger.info(f"[API Gateway] 结果包含的键: {list(result.keys())}")
    except ValueError as exc:
        logger.error(f"[API Gateway] ValueError: {exc}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.error(f"[API Gateway] Exception: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"智能体编排执行失败：{exc}") from exc
    workflow_response = InterviewWorkflowResponse.model_validate(result)
    try:
        _validate_interview_workflow_contracts(workflow_response)
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"智能体编排输出不符合契约：{exc}") from exc
    persist_warning = _persist_interview_workflow_result_safe(
        workflow_response,
        current_user=current_user,
        client_ip=request.client.host if request.client else None,
    )
    if persist_warning:
        workflow_response.errors.append(persist_warning)
        if workflow_response.status == "ok":
            workflow_response.status = "partial"
    return workflow_response


@app.get("/api/agents/interview-workflow/history", response_model=InterviewWorkflowHistoryListResponse)
def list_interview_workflow_history(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
) -> InterviewWorkflowHistoryListResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            items, total = _query_interview_workflow_history(cur, user_id=user_id, page=page, page_size=page_size)

    return InterviewWorkflowHistoryListResponse(items=items, page=page, page_size=page_size, total=total)


@app.post("/api/agents/interview-chat/sessions", response_model=InterviewChatSessionSnapshot)
def create_interview_chat_session(
    payload: InterviewChatSessionCreateRequest,
    request: Request,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewChatSessionSnapshot:
    _require_roles(current_user, {"job_seeker", "admin"})
    request_contract_payload = payload.model_dump(mode="json", exclude_none=True)
    try:
        validate_with_schema(request_contract_payload, INTERVIEW_CHAT_SESSION_CREATE_SCHEMA_FILENAME)
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=f"创建会话请求不符合契约：{exc}") from exc
    try:
        snapshot = _create_interview_chat_session_for_user(
            user_id=int(current_user["user_id"]),
            target_job_title=payload.target_job_title,
            request_id=payload.request_id,
            interview_mode=payload.interview_mode,
            client_ip=request.client.host if request.client else None,
        )
        _validate_interview_chat_session_state_contract(snapshot)
        return snapshot
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"创建会话输出不符合契约：{exc}") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"创建对话面试会话失败：{exc}") from exc


@app.post("/api/agents/interview-chat/sessions/{session_id}/messages", response_model=InterviewChatMessageResponse)
def send_interview_chat_message(
    session_id: int,
    payload: InterviewChatMessageRequest,
    request: Request,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewChatMessageResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    request_contract_payload = payload.model_dump(mode="json")
    try:
        validate_with_schema(request_contract_payload, INTERVIEW_CHAT_MESSAGE_SCHEMA_FILENAME)
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=f"提交消息请求不符合契约：{exc}") from exc
    try:
        session_snapshot, next_question = _submit_interview_chat_message_for_user(
            user_id=int(current_user["user_id"]),
            session_id=session_id,
            answer=payload.answer,
            client_ip=request.client.host if request.client else None,
        )
        response = InterviewChatMessageResponse(session=session_snapshot, next_question=next_question)
        _validate_interview_chat_session_state_contract(response.session)
        return response
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"面试消息输出不符合契约：{exc}") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"提交面试回答失败：{exc}") from exc


@app.post("/api/agents/interview-chat/sessions/{session_id}/actions", response_model=InterviewChatActionResponse)
def operate_interview_chat_session(
    session_id: int,
    payload: InterviewChatActionRequest,
    request: Request,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewChatActionResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    try:
        session_snapshot, action_message, next_question = _operate_interview_chat_session_for_user(
            user_id=int(current_user["user_id"]),
            session_id=session_id,
            action=payload.action,
            client_ip=request.client.host if request.client else None,
        )
        response = InterviewChatActionResponse(
            session=session_snapshot,
            action_message=action_message,
            next_question=next_question,
        )
        _validate_interview_chat_session_state_contract(response.session)
        return response
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"会话动作输出不符合契约：{exc}") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"执行会话动作失败：{exc}") from exc


@app.get("/api/agents/interview-chat/sessions/{session_id}", response_model=InterviewChatSessionSnapshot)
def get_interview_chat_session(
    session_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewChatSessionSnapshot:
    _require_roles(current_user, {"job_seeker", "admin"})
    try:
        snapshot = _get_interview_chat_session_for_user(
            user_id=int(current_user["user_id"]),
            session_id=session_id,
        )
        _validate_interview_chat_session_state_contract(snapshot)
        return snapshot
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"会话详情输出不符合契约：{exc}") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"获取会话详情失败：{exc}") from exc

@app.get("/api/agents/interview-chat/sessions/{session_id}/events")
async def stream_interview_chat_session_events(
    session_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
    poll_interval: float = Query(default=1.5, ge=0.5, le=10.0),
    max_events: int = Query(default=120, ge=1, le=600),
    last_event_id: str | None = Header(default=None, alias="Last-Event-ID"),
) -> StreamingResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    user_id = int(current_user["user_id"])
    try:
        _get_interview_chat_session_for_user(user_id=user_id, session_id=session_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"初始化会话流失败：{exc}") from exc

    async def _event_stream() -> Any:
        previous_event_id = _normalize_optional_text(last_event_id)
        emitted = 0
        while emitted < max_events:
            try:
                stream_state = _load_interview_chat_stream_state(user_id=user_id, session_id=session_id)
            except LookupError:
                yield _encode_sse_event(
                    event="error",
                    data={"detail": "会话不存在或无权限访问。"},
                )
                return
            except Exception as exc:
                yield _encode_sse_event(
                    event="error",
                    data={"detail": f"会话流读取失败：{exc}"},
                )
                return

            event_id = stream_state["event_id"]
            if event_id != previous_event_id:
                try:
                    _validate_interview_chat_session_state_contract(stream_state["session_snapshot"])
                except (SchemaValidationError, FileNotFoundError) as exc:
                    yield _encode_sse_event(
                        event="error",
                        data={"detail": f"会话流快照不符合契约：{exc}"},
                    )
                    return
                yield _encode_sse_event(
                    event="session_snapshot",
                    event_id=event_id,
                    data={
                        "session": stream_state["session_snapshot"].model_dump(mode="json"),
                        "server_time": _iso_now(),
                    },
                )
                previous_event_id = event_id
            else:
                yield _encode_sse_comment("keepalive")
            emitted += 1
            await asyncio.sleep(poll_interval)

        yield _encode_sse_event(
            event="done",
            event_id=previous_event_id,
            data={"reason": "max_events_reached", "session_id": session_id},
        )

    return StreamingResponse(
        _event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/agents/interview-chat/sessions/{session_id}/finalize", response_model=InterviewChatReportResponse)
def finalize_interview_chat_session(
    session_id: int,
    request: Request,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewChatReportResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    try:
        report = _finalize_interview_chat_session_for_user(
            user_id=int(current_user["user_id"]),
            session_id=session_id,
            role_type=str(current_user.get("role_type") or "job_seeker"),
            client_ip=request.client.host if request.client else None,
        )
        _validate_interview_chat_finalize_contract(report)
        return report
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"对话面试报告输出不符合契约：{exc}") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"生成对话面试报告失败：{exc}") from exc


@app.get("/api/agents/interview-chat/sessions/{session_id}/report", response_model=InterviewChatReportResponse)
def get_interview_chat_report(
    session_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> InterviewChatReportResponse:
    _require_roles(current_user, {"job_seeker", "admin"})
    try:
        report = _get_interview_chat_report_for_user(
            user_id=int(current_user["user_id"]),
            session_id=session_id,
        )
        _validate_interview_chat_finalize_contract(report)
        return report
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (SchemaValidationError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=f"报告读取输出不符合契约：{exc}") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"读取对话面试报告失败：{exc}") from exc

@app.get("/api/dashboard/hr", response_model=HrDashboardResponse)
def get_hr_dashboard(current_user: dict[str, Any] = Depends(_require_current_user)) -> HrDashboardResponse:
    _require_roles(current_user, {"hr", "admin"})
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])
    owner_clause = "j.created_by = %s" if role_type == "hr" else "1=1"
    owner_params: list[Any] = [user_id] if role_type == "hr" else []

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT COUNT(1) AS total FROM jobs j WHERE j.deleted_at IS NULL AND {owner_clause} AND j.status = 'published'",
                tuple(owner_params),
            )
            published_jobs = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT COUNT(1) AS total
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                WHERE a.deleted_at IS NULL
                  AND j.deleted_at IS NULL
                  AND {owner_clause}
                """,
                tuple(owner_params),
            )
            total_applications = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT COUNT(1) AS total
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                WHERE a.deleted_at IS NULL
                  AND j.deleted_at IS NULL
                  AND {owner_clause}
                  AND a.status IN ('reviewing', 'interview')
                """,
                tuple(owner_params),
            )
            reviewing_count = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT COUNT(1) AS total
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                WHERE a.deleted_at IS NULL
                  AND j.deleted_at IS NULL
                  AND {owner_clause}
                  AND a.status = 'offer'
                """,
                tuple(owner_params),
            )
            offer_count = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT COUNT(1) AS total
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                WHERE a.deleted_at IS NULL
                  AND j.deleted_at IS NULL
                  AND {owner_clause}
                  AND a.status = 'hired'
                """,
                tuple(owner_params),
            )
            hired_count = int(cur.fetchone()["total"])

            cur.execute("SELECT COUNT(1) AS total FROM user_notifications WHERE user_id = %s AND is_read = FALSE", (user_id,))
            unread_notifications = int(cur.fetchone()["total"])
            cur.execute(
                "SELECT COUNT(1) AS total FROM user_todo_items WHERE user_id = %s AND status = 'pending'",
                (user_id,),
            )
            pending_todos = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       FALSE AS is_favorited
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE j.deleted_at IS NULL
                  AND {owner_clause}
                ORDER BY COALESCE(j.publish_time, j.created_at) DESC
                LIMIT 8
                """,
                tuple(owner_params),
            )
            recent_job_rows = cur.fetchall()

            cur.execute(
                f"""
                SELECT a.application_id, a.job_id, j.title AS job_title, c.name AS company_name,
                       a.resume_id, a.status, a.match_score, a.cover_letter, a.applied_time, a.last_update
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE a.deleted_at IS NULL
                  AND j.deleted_at IS NULL
                  AND {owner_clause}
                ORDER BY a.applied_time DESC
                LIMIT 8
                """,
                tuple(owner_params),
            )
            recent_application_rows = cur.fetchall()

            cur.execute(
                """
                SELECT announcement_id, title, content, publish_time
                FROM system_announcements
                WHERE status = 'published'
                  AND target_role IN ('all', 'hr')
                  AND (publish_time IS NULL OR publish_time <= CURRENT_TIMESTAMP)
                ORDER BY COALESCE(publish_time, created_at) DESC
                LIMIT 5
                """
            )
            announcement_rows = cur.fetchall()

    metrics = [
        DashboardMetricItem(key="published_jobs", label="在线岗位", value=str(published_jobs)),
        DashboardMetricItem(key="applications", label="累计投递", value=str(total_applications)),
        DashboardMetricItem(key="reviewing", label="筛选/面试中", value=str(reviewing_count)),
        DashboardMetricItem(key="offers", label="发放Offer", value=str(offer_count)),
        DashboardMetricItem(key="hired", label="已录用", value=str(hired_count)),
    ]
    return HrDashboardResponse(
        metrics=metrics,
        recent_jobs=[_build_job_item(row) for row in recent_job_rows],
        recent_applications=[_build_application_item(row) for row in recent_application_rows],
        announcements=[_build_announcement_item(row) for row in announcement_rows],
        unread_notifications=unread_notifications,
        pending_todos=pending_todos,
    )


@app.get("/api/notifications", response_model=NotificationListResponse)
def list_notifications(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    is_read: bool | None = Query(default=None),
) -> NotificationListResponse:
    user_id = int(current_user["user_id"])
    offset = (page - 1) * page_size
    where_clauses = ["user_id = %s"]
    params: list[Any] = [user_id]

    if is_read is not None:
        where_clauses.append("is_read = %s")
        params.append(is_read)
    where_sql = " AND ".join(where_clauses)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(1) AS total FROM user_notifications WHERE {where_sql}", tuple(params))
            total = int(cur.fetchone()["total"])
            cur.execute(
                f"""
                SELECT notification_id, biz_type, biz_id, title, content, is_read, read_at, created_at
                FROM user_notifications
                WHERE {where_sql}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                tuple([*params, page_size, offset]),
            )
            rows = cur.fetchall()

    return NotificationListResponse(
        items=[_build_notification_item(row) for row in rows],
        page=page,
        page_size=page_size,
        total=total,
    )


@app.patch("/api/notifications/{notification_id}/read", response_model=ActionMessageResponse)
def mark_notification_read(
    notification_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ActionMessageResponse:
    user_id = int(current_user["user_id"])
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE user_notifications
                SET is_read = TRUE,
                    read_at = COALESCE(read_at, CURRENT_TIMESTAMP)
                WHERE notification_id = %s
                  AND user_id = %s
                """,
                (notification_id, user_id),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="通知不存在。")
            conn.commit()
    return ActionMessageResponse(message="通知已标记已读")


@app.patch("/api/notifications/read-all", response_model=ActionMessageResponse)
def mark_all_notifications_read(current_user: dict[str, Any] = Depends(_require_current_user)) -> ActionMessageResponse:
    user_id = int(current_user["user_id"])
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE user_notifications
                SET is_read = TRUE,
                    read_at = COALESCE(read_at, CURRENT_TIMESTAMP)
                WHERE user_id = %s
                  AND is_read = FALSE
                """,
                (user_id,),
            )
            conn.commit()
    return ActionMessageResponse(message="全部通知已标记已读")


@app.get("/api/todos", response_model=TodoListResponse)
def list_todos(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: str | None = Query(default=None),
) -> TodoListResponse:
    user_id = int(current_user["user_id"])
    offset = (page - 1) * page_size
    where_clauses = ["user_id = %s"]
    params: list[Any] = [user_id]

    if status is not None:
        normalized_status = _normalize_todo_status(status)
        where_clauses.append("status = %s")
        params.append(normalized_status)
    where_sql = " AND ".join(where_clauses)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(1) AS total FROM user_todo_items WHERE {where_sql}", tuple(params))
            total = int(cur.fetchone()["total"])
            cur.execute(
                f"""
                SELECT todo_id, title, description, status, priority, action_url, due_at, created_at, updated_at
                FROM user_todo_items
                WHERE {where_sql}
                ORDER BY
                    CASE status WHEN 'pending' THEN 0 ELSE 1 END,
                    COALESCE(due_at, created_at) ASC
                LIMIT %s OFFSET %s
                """,
                tuple([*params, page_size, offset]),
            )
            rows = cur.fetchall()

    return TodoListResponse(
        items=[_build_todo_item(row) for row in rows],
        page=page,
        page_size=page_size,
        total=total,
    )


@app.post("/api/todos", response_model=TodoItem, status_code=201)
def create_todo(
    payload: TodoCreateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> TodoItem:
    user_id = int(current_user["user_id"])
    priority = _normalize_todo_priority(payload.priority)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO user_todo_items (
                    user_id, title, description, status, priority, action_url, due_at, created_at, updated_at
                )
                VALUES (%s, %s, %s, 'pending', %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                RETURNING todo_id
                """,
                (
                    user_id,
                    payload.title.strip(),
                    _normalize_optional_text(payload.description),
                    priority,
                    _normalize_optional_text(payload.action_url),
                    payload.due_at,
                ),
            )
            inserted = cur.fetchone()
            if not inserted:
                raise HTTPException(status_code=500, detail="待办创建失败，请稍后重试。")
            todo_id = int(inserted["todo_id"])
            cur.execute(
                """
                SELECT todo_id, title, description, status, priority, action_url, due_at, created_at, updated_at
                FROM user_todo_items
                WHERE todo_id = %s
                  AND user_id = %s
                LIMIT 1
                """,
                (todo_id, user_id),
            )
            row = cur.fetchone()
            conn.commit()

    if not row:
        raise HTTPException(status_code=500, detail="待办创建成功但读取失败。")
    return _build_todo_item(row)


@app.patch("/api/todos/{todo_id}/status", response_model=TodoItem)
def update_todo_status(
    todo_id: int,
    payload: TodoStatusUpdateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> TodoItem:
    user_id = int(current_user["user_id"])
    status = _normalize_todo_status(payload.status)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE user_todo_items
                SET status = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE todo_id = %s
                  AND user_id = %s
                """,
                (status, todo_id, user_id),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="待办不存在。")
            cur.execute(
                """
                SELECT todo_id, title, description, status, priority, action_url, due_at, created_at, updated_at
                FROM user_todo_items
                WHERE todo_id = %s
                  AND user_id = %s
                LIMIT 1
                """,
                (todo_id, user_id),
            )
            row = cur.fetchone()
            conn.commit()

    if not row:
        raise HTTPException(status_code=404, detail="待办不存在。")
    return _build_todo_item(row)


@app.get("/api/jobs/favorites", response_model=JobListResponse)
def list_favorite_jobs(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> JobListResponse:
    _require_roles(current_user, {"job_seeker"})
    user_id = int(current_user["user_id"])
    offset = (page - 1) * page_size

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(1) AS total
                FROM job_favorites jf
                JOIN jobs j ON j.job_id = jf.job_id
                WHERE jf.user_id = %s
                  AND j.deleted_at IS NULL
                  AND j.status = 'published'
                """,
                (user_id,),
            )
            total = int(cur.fetchone()["total"])

            cur.execute(
                """
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       TRUE AS is_favorited
                FROM job_favorites jf
                JOIN jobs j ON j.job_id = jf.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE jf.user_id = %s
                  AND j.deleted_at IS NULL
                  AND j.status = 'published'
                ORDER BY jf.created_at DESC
                LIMIT %s OFFSET %s
                """,
                (user_id, page_size, offset),
            )
            rows = cur.fetchall()

    items = [_build_job_item(row) for row in rows]
    return JobListResponse(items=items, page=page, page_size=page_size, total=total)


@app.get("/api/jobs", response_model=JobListResponse)
def list_jobs(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    keyword: str | None = Query(default=None),
    city: str | None = Query(default=None),
    category: str | None = Query(default=None),
    status: str | None = Query(default=None),
    mine: bool = Query(default=False),
) -> JobListResponse:
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])
    offset = (page - 1) * page_size

    where_clauses = ["j.deleted_at IS NULL"]
    params: list[Any] = []

    if role_type == "job_seeker":
        where_clauses.append("j.status = 'published'")
    elif status is not None:
        where_clauses.append("j.status = %s")
        params.append(_normalize_job_status(status))

    if mine:
        where_clauses.append("j.created_by = %s")
        params.append(user_id)

    normalized_keyword = _normalize_optional_text(keyword)
    if normalized_keyword:
        fuzzy = f"%{normalized_keyword}%"
        where_clauses.append("(j.title ILIKE %s OR c.name ILIKE %s)")
        params.extend([fuzzy, fuzzy])

    normalized_city = _normalize_optional_text(city)
    if normalized_city:
        where_clauses.append("j.city = %s")
        params.append(normalized_city)

    normalized_category = _normalize_optional_text(category)
    if normalized_category:
        where_clauses.append("j.category = %s")
        params.append(normalized_category)

    where_sql = " AND ".join(where_clauses)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT COUNT(1) AS total
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE {where_sql}
                """,
                tuple(params),
            )
            total = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       CASE WHEN jf.favorite_id IS NULL THEN FALSE ELSE TRUE END AS is_favorited
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                LEFT JOIN job_favorites jf ON jf.job_id = j.job_id AND jf.user_id = %s
                WHERE {where_sql}
                ORDER BY COALESCE(j.publish_time, j.created_at) DESC
                LIMIT %s OFFSET %s
                """,
                tuple([user_id, *params, page_size, offset]),
            )
            rows = cur.fetchall()

    items = [_build_job_item(row) for row in rows]
    return JobListResponse(items=items, page=page, page_size=page_size, total=total)


@app.post("/api/jobs", response_model=JobItem, status_code=201)
def create_job(
    payload: JobCreateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobItem:
    _require_roles(current_user, {"hr", "admin"})
    status = _normalize_job_status(payload.status)
    now = datetime.now()
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            company_id = _resolve_company_for_job_creation(cur, current_user, payload.company_id)
            cur.execute(
                """
                INSERT INTO jobs (
                    company_id, title, category, description, requirements, salary_type, salary_min, salary_max,
                    city, experience_required, education_required, status, publish_time, close_time,
                    created_by, created_at, updated_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                RETURNING job_id
                """,
                (
                    company_id,
                    payload.title.strip(),
                    _normalize_optional_text(payload.category),
                    _normalize_optional_text(payload.description),
                    _normalize_optional_text(payload.requirements),
                    payload.salary_type.strip().lower(),
                    payload.salary_min,
                    payload.salary_max,
                    _normalize_optional_text(payload.city),
                    _normalize_optional_text(payload.experience_required),
                    _normalize_optional_text(payload.education_required),
                    status,
                    now if status == "published" else None,
                    payload.close_time,
                    user_id,
                ),
            )
            inserted = cur.fetchone()
            if not inserted:
                raise HTTPException(status_code=500, detail="岗位创建失败，请稍后重试。")
            job_id = int(inserted["job_id"])
            cur.execute(
                """
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       FALSE AS is_favorited
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE j.job_id = %s
                  AND j.deleted_at IS NULL
                LIMIT 1
                """,
                (job_id,),
            )
            row = cur.fetchone()
            conn.commit()

    if not row:
        raise HTTPException(status_code=500, detail="岗位创建成功但读取失败，请稍后重试。")
    return _build_job_item(row)


@app.get("/api/jobs/{job_id}/requirements-profile", response_model=JobRequirementProfileResponse)
def get_job_requirement_profile(job_id: int) -> JobRequirementProfileResponse:
    with get_db_connection() as conn:
        try:
            profile = fetch_job_requirement_profile(conn, job_id)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return JobRequirementProfileResponse(**profile)


@app.get("/api/jobs/{job_id}", response_model=JobItem)
def get_job_detail(
    job_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobItem:
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       CASE WHEN jf.favorite_id IS NULL THEN FALSE ELSE TRUE END AS is_favorited
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                LEFT JOIN job_favorites jf ON jf.job_id = j.job_id AND jf.user_id = %s
                WHERE j.job_id = %s
                  AND j.deleted_at IS NULL
                LIMIT 1
                """,
                (user_id, job_id),
            )
            row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="岗位不存在。")

    if role_type == "job_seeker" and str(row["status"]) != "published":
        raise HTTPException(status_code=404, detail="岗位不存在或不可见。")
    return _build_job_item(row)


@app.put("/api/jobs/{job_id}", response_model=JobItem)
def update_job(
    job_id: int,
    payload: JobUpdateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobItem:
    _require_roles(current_user, {"hr", "admin"})
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="请至少传入一个需要更新的字段。")

    set_fragments: list[str] = []
    params: list[Any] = []
    status_value: str | None = None

    column_map = {
        "title": "title",
        "category": "category",
        "description": "description",
        "requirements": "requirements",
        "salary_type": "salary_type",
        "salary_min": "salary_min",
        "salary_max": "salary_max",
        "city": "city",
        "experience_required": "experience_required",
        "education_required": "education_required",
        "close_time": "close_time",
    }

    for key, value in updates.items():
        if key == "status":
            status_value = _normalize_job_status(str(value))
            set_fragments.append("status = %s")
            params.append(status_value)
            continue

        column = column_map.get(key)
        if not column:
            continue

        if isinstance(value, str):
            normalized = value.strip()
            if key == "title" and not normalized:
                raise HTTPException(status_code=400, detail="岗位标题不能为空。")
            value = normalized if normalized else None

        set_fragments.append(f"{column} = %s")
        params.append(value)

    if not set_fragments:
        raise HTTPException(status_code=400, detail="请求中没有可更新字段。")

    if status_value == "published":
        set_fragments.append("publish_time = COALESCE(publish_time, CURRENT_TIMESTAMP)")
    set_fragments.append("updated_at = CURRENT_TIMESTAMP")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT created_by FROM jobs WHERE job_id = %s AND deleted_at IS NULL LIMIT 1", (job_id,))
            existing = cur.fetchone()
            if not existing:
                raise HTTPException(status_code=404, detail="岗位不存在。")
            if role_type == "hr" and int(existing["created_by"] or 0) != user_id:
                raise HTTPException(status_code=403, detail="你无权修改该岗位。")

            cur.execute(
                f"UPDATE jobs SET {', '.join(set_fragments)} WHERE job_id = %s",
                tuple([*params, job_id]),
            )
            cur.execute(
                """
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       FALSE AS is_favorited
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE j.job_id = %s
                  AND j.deleted_at IS NULL
                LIMIT 1
                """,
                (job_id,),
            )
            row = cur.fetchone()
            conn.commit()

    if not row:
        raise HTTPException(status_code=404, detail="岗位不存在。")
    return _build_job_item(row)


@app.patch("/api/jobs/{job_id}/status", response_model=JobItem)
def update_job_status(
    job_id: int,
    payload: JobStatusUpdateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> JobItem:
    _require_roles(current_user, {"hr", "admin"})
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])
    status = _normalize_job_status(payload.status)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT created_by FROM jobs WHERE job_id = %s AND deleted_at IS NULL LIMIT 1", (job_id,))
            existing = cur.fetchone()
            if not existing:
                raise HTTPException(status_code=404, detail="岗位不存在。")
            if role_type == "hr" and int(existing["created_by"] or 0) != user_id:
                raise HTTPException(status_code=403, detail="你无权更新该岗位状态。")

            cur.execute(
                """
                UPDATE jobs
                SET status = %s,
                    publish_time = CASE
                        WHEN %s = 'published' THEN COALESCE(publish_time, CURRENT_TIMESTAMP)
                        ELSE publish_time
                    END,
                    updated_at = CURRENT_TIMESTAMP
                WHERE job_id = %s
                """,
                (status, status, job_id),
            )
            cur.execute(
                """
                SELECT j.job_id, j.company_id, c.name AS company_name, j.title, j.category, j.description, j.requirements,
                       j.salary_type, j.salary_min, j.salary_max, j.city, j.experience_required, j.education_required,
                       j.status, j.publish_time, j.close_time, j.created_by, j.created_at, j.updated_at,
                       FALSE AS is_favorited
                FROM jobs j
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE j.job_id = %s
                  AND j.deleted_at IS NULL
                LIMIT 1
                """,
                (job_id,),
            )
            row = cur.fetchone()
            conn.commit()

    if not row:
        raise HTTPException(status_code=404, detail="岗位不存在。")
    return _build_job_item(row)


@app.post("/api/jobs/{job_id}/favorite", response_model=ActionMessageResponse)
def add_job_favorite(
    job_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ActionMessageResponse:
    _require_roles(current_user, {"job_seeker"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM jobs WHERE job_id = %s AND deleted_at IS NULL AND status = 'published' LIMIT 1",
                (job_id,),
            )
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="岗位不存在或不可收藏。")
            cur.execute(
                """
                INSERT INTO job_favorites (user_id, job_id, created_at)
                VALUES (%s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT (user_id, job_id) DO NOTHING
                """,
                (user_id, job_id),
            )
            conn.commit()
    return ActionMessageResponse(message="收藏成功")


@app.delete("/api/jobs/{job_id}/favorite", response_model=ActionMessageResponse)
def remove_job_favorite(
    job_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ActionMessageResponse:
    _require_roles(current_user, {"job_seeker"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM job_favorites WHERE user_id = %s AND job_id = %s", (user_id, job_id))
            conn.commit()
    return ActionMessageResponse(message="已取消收藏")


@app.post("/api/jobs/{job_id}/apply", response_model=ApplicationItem, status_code=201)
def apply_job(
    job_id: int,
    payload: ApplicationCreateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ApplicationItem:
    _require_roles(current_user, {"job_seeker"})
    user_id = int(current_user["user_id"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT job_id, title, created_by, close_time
                FROM jobs
                WHERE job_id = %s
                  AND deleted_at IS NULL
                  AND status = 'published'
                LIMIT 1
                """,
                (job_id,),
            )
            job_row = cur.fetchone()
            if not job_row:
                raise HTTPException(status_code=404, detail="岗位不存在或暂不可投递。")
            close_time = job_row.get("close_time")
            if isinstance(close_time, datetime) and close_time < datetime.now():
                raise HTTPException(status_code=400, detail="岗位已截止投递。")

            cur.execute(
                """
                SELECT application_id, status
                FROM applications
                WHERE user_id = %s
                  AND job_id = %s
                  AND deleted_at IS NULL
                ORDER BY applied_time DESC
                LIMIT 1
                """,
                (user_id, job_id),
            )
            latest = cur.fetchone()
            if latest and str(latest["status"]) in APPLICATION_ACTIVE_STATUSES:
                raise HTTPException(status_code=409, detail="你已投递该岗位，请勿重复投递。")

            resume_id = _resolve_resume_id_for_application(cur, user_id, payload.resume_id)
            cover_letter = _normalize_optional_text(payload.cover_letter)

            cur.execute(
                """
                INSERT INTO applications (
                    job_id, user_id, resume_id, cover_letter, status, applied_time, last_update, deleted_at
                )
                VALUES (%s, %s, %s, %s, 'applied', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, NULL)
                RETURNING application_id
                """,
                (job_id, user_id, resume_id, cover_letter),
            )
            inserted = cur.fetchone()
            if not inserted:
                raise HTTPException(status_code=500, detail="投递失败，请稍后重试。")
            application_id = int(inserted["application_id"])

            cur.execute(
                """
                INSERT INTO application_status_logs (
                    application_id, from_status, to_status, operator_id, operator_type, remark, created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                """,
                (application_id, None, "applied", user_id, "job_seeker", "用户发起投递"),
            )

            creator_id = int(job_row["created_by"] or 0)
            if creator_id and creator_id != user_id:
                cur.execute(
                    """
                    INSERT INTO user_notifications (
                        user_id, biz_type, biz_id, title, content, is_read, created_at
                    )
                    VALUES (%s, 'application', %s, %s, %s, FALSE, CURRENT_TIMESTAMP)
                    """,
                    (
                        creator_id,
                        application_id,
                        "收到新的岗位投递",
                        f"岗位《{job_row['title']}》收到新的求职投递，请及时处理。",
                    ),
                )

            cur.execute(
                """
                SELECT a.application_id, a.job_id, j.title AS job_title, c.name AS company_name,
                       a.resume_id, a.status, a.match_score, a.cover_letter, a.applied_time, a.last_update
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE a.application_id = %s
                LIMIT 1
                """,
                (application_id,),
            )
            row = cur.fetchone()
            conn.commit()

    if not row:
        raise HTTPException(status_code=500, detail="投递成功但读取结果失败。")
    return _build_application_item(row)


@app.get("/api/applications/my", response_model=ApplicationListResponse)
def list_my_applications(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: str | None = Query(default=None),
) -> ApplicationListResponse:
    _require_roles(current_user, {"job_seeker"})
    user_id = int(current_user["user_id"])
    offset = (page - 1) * page_size

    where_clauses = ["a.user_id = %s", "a.deleted_at IS NULL"]
    params: list[Any] = [user_id]
    if status is not None:
        where_clauses.append("a.status = %s")
        params.append(_normalize_application_status(status))
    where_sql = " AND ".join(where_clauses)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT COUNT(1) AS total FROM applications a WHERE {where_sql}",
                tuple(params),
            )
            total = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT a.application_id, a.job_id, j.title AS job_title, c.name AS company_name,
                       a.resume_id, a.status, a.match_score, a.cover_letter, a.applied_time, a.last_update
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE {where_sql}
                ORDER BY a.applied_time DESC
                LIMIT %s OFFSET %s
                """,
                tuple([*params, page_size, offset]),
            )
            rows = cur.fetchall()

    items = [_build_application_item(row) for row in rows]
    return ApplicationListResponse(items=items, page=page, page_size=page_size, total=total)

@app.get("/api/applications", response_model=ApplicationListResponse)
def list_applications_for_hr(
    current_user: dict[str, Any] = Depends(_require_current_user),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: str | None = Query(default=None),
    job_id: int | None = Query(default=None),
) -> ApplicationListResponse:
    _require_roles(current_user, {"hr", "admin"})
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])
    offset = (page - 1) * page_size

    where_clauses = ["a.deleted_at IS NULL", "j.deleted_at IS NULL"]
    params: list[Any] = []

    if role_type == "hr":
        where_clauses.append("j.created_by = %s")
        params.append(user_id)

    if job_id is not None:
        where_clauses.append("a.job_id = %s")
        params.append(job_id)

    if status is not None:
        where_clauses.append("a.status = %s")
        params.append(_normalize_application_status(status))

    where_sql = " AND ".join(where_clauses)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT COUNT(1) AS total
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                WHERE {where_sql}
                """,
                tuple(params),
            )
            total = int(cur.fetchone()["total"])

            cur.execute(
                f"""
                SELECT a.application_id, a.job_id, j.title AS job_title, c.name AS company_name,
                       a.resume_id, a.status, a.match_score, a.cover_letter, a.applied_time, a.last_update
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE {where_sql}
                ORDER BY a.applied_time DESC
                LIMIT %s OFFSET %s
                """,
                tuple([*params, page_size, offset]),
            )
            rows = cur.fetchall()

    items = [_build_application_item(row) for row in rows]
    return ApplicationListResponse(items=items, page=page, page_size=page_size, total=total)


@app.get("/api/applications/{application_id}", response_model=ApplicationDetailResponse)
def get_application_detail(
    application_id: int,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ApplicationDetailResponse:
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT a.application_id, a.user_id, a.job_id, j.title AS job_title, c.name AS company_name,
                       a.resume_id, a.status, a.match_score, a.cover_letter, a.applied_time, a.last_update,
                       j.created_by
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE a.application_id = %s
                  AND a.deleted_at IS NULL
                LIMIT 1
                """,
                (application_id,),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="投递记录不存在。")

            if role_type == "job_seeker" and int(row["user_id"]) != user_id:
                raise HTTPException(status_code=403, detail="你无权查看该投递记录。")
            if role_type == "hr" and int(row["created_by"] or 0) != user_id:
                raise HTTPException(status_code=403, detail="你无权查看该投递记录。")

            cur.execute(
                """
                SELECT log_id, from_status, to_status, operator_id, operator_type, remark, created_at
                FROM application_status_logs
                WHERE application_id = %s
                ORDER BY created_at DESC
                """,
                (application_id,),
            )
            logs = cur.fetchall()

    return ApplicationDetailResponse(
        application=_build_application_item(row),
        logs=[_build_application_log_item(log) for log in logs],
    )


@app.patch("/api/applications/{application_id}/status", response_model=ApplicationDetailResponse)
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdateRequest,
    current_user: dict[str, Any] = Depends(_require_current_user),
) -> ApplicationDetailResponse:
    _require_roles(current_user, {"hr", "admin"})
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])
    to_status = _normalize_application_status(payload.status)
    remark = _normalize_optional_text(payload.remark)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT a.application_id, a.user_id, a.status, a.job_id, j.title AS job_title, j.created_by
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                WHERE a.application_id = %s
                  AND a.deleted_at IS NULL
                LIMIT 1
                """,
                (application_id,),
            )
            existing = cur.fetchone()
            if not existing:
                raise HTTPException(status_code=404, detail="投递记录不存在。")
            if role_type == "hr" and int(existing["created_by"] or 0) != user_id:
                raise HTTPException(status_code=403, detail="你无权更新该投递状态。")

            from_status = str(existing["status"])
            if from_status != to_status:
                cur.execute(
                    """
                    UPDATE applications
                    SET status = %s,
                        last_update = CURRENT_TIMESTAMP
                    WHERE application_id = %s
                    """,
                    (to_status, application_id),
                )
                cur.execute(
                    """
                    INSERT INTO application_status_logs (
                        application_id, from_status, to_status, operator_id, operator_type, remark, created_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                    """,
                    (application_id, from_status, to_status, user_id, role_type, remark),
                )
                cur.execute(
                    """
                    INSERT INTO user_notifications (
                        user_id, biz_type, biz_id, title, content, is_read, created_at
                    )
                    VALUES (%s, 'application', %s, %s, %s, FALSE, CURRENT_TIMESTAMP)
                    """,
                    (
                        int(existing["user_id"]),
                        application_id,
                        "投递状态已更新",
                        f"你投递的岗位《{existing['job_title']}》状态已更新为：{to_status}",
                    ),
                )

            cur.execute(
                """
                SELECT a.application_id, a.job_id, j.title AS job_title, c.name AS company_name,
                       a.resume_id, a.status, a.match_score, a.cover_letter, a.applied_time, a.last_update
                FROM applications a
                JOIN jobs j ON j.job_id = a.job_id
                LEFT JOIN companies c ON c.company_id = j.company_id
                WHERE a.application_id = %s
                LIMIT 1
                """,
                (application_id,),
            )
            row = cur.fetchone()
            cur.execute(
                """
                SELECT log_id, from_status, to_status, operator_id, operator_type, remark, created_at
                FROM application_status_logs
                WHERE application_id = %s
                ORDER BY created_at DESC
                """,
                (application_id,),
            )
            logs = cur.fetchall()
            conn.commit()

    if not row:
        raise HTTPException(status_code=404, detail="投递记录不存在。")
    return ApplicationDetailResponse(
        application=_build_application_item(row),
        logs=[_build_application_log_item(log) for log in logs],
    )



@app.get("/api/learning-recommendations/users")
def list_learning_recommendation_users() -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        return fetch_learning_users(conn)


@app.get("/api/learning-recommendations/jobs")
def list_learning_recommendation_jobs() -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        return fetch_learning_jobs(conn)


@app.get("/api/learning-recommendations/knowledge-base")
def list_learning_knowledge_base(
    skill: str | None = Query(default=None, description="按技能标签过滤"),
    resource_type: str | None = Query(default=None, description="按资源类型过滤"),
    difficulty: str | None = Query(default=None, description="按难度过滤"),
) -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        return fetch_learning_knowledge_base(
            conn,
            skill=skill,
            resource_type=resource_type,
            difficulty=difficulty,
        )


@app.get("/api/learning-recommendations/resource-library")
def list_learning_resource_library(
    skill: str | None = Query(default=None, description="filter by skill or tag"),
    resource_type: str | None = Query(default=None, description="filter by resource type or category"),
    difficulty: str | None = Query(default=None, description="filter by difficulty"),
) -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        return fetch_learning_knowledge_base(
            conn,
            skill=skill,
            resource_type=resource_type,
            difficulty=difficulty,
        )


@app.post("/api/learning-recommendations")
def create_learning_recommendation(payload: LearningRecommendationRequest) -> dict[str, Any]:
    try:
        with get_db_connection() as conn:
            recommendation = _build_learning_recommendation_from_real_data(conn, payload)
            if payload.persist:
                recommendation["plan_id"] = save_learning_recommendation(conn, recommendation)
            return recommendation
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/learning-recommendations/gap-analysis")
def create_learning_gap_analysis(payload: LearningRecommendationRequest) -> dict[str, Any]:
    try:
        with get_db_connection() as conn:
            context = fetch_learning_context(conn, payload.user_id, payload.target_job_id)
            return {
                "user_id": payload.user_id,
                "target_job_id": payload.target_job_id,
                "gap_analysis": analyze_gap(context["user_profile"], context["job_requirement"]),
                "data_sources": _learning_recommendation_data_sources(context),
            }
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/learning-recommendations/recommended-resources")
def create_learning_recommended_resources(
    payload: LearningRecommendationRequest,
    limit: int = Query(default=12, ge=1, le=50),
) -> dict[str, Any]:
    try:
        with get_db_connection() as conn:
            recommendation = _build_learning_recommendation_from_real_data(conn, payload)
            return {
                "user_id": payload.user_id,
                "target_job_id": payload.target_job_id,
                "recommended_resources": recommendation["recommended_resources"][:limit],
                "knowledge_base_summary": recommendation["knowledge_base_summary"],
                "recommendation_meta": recommendation["recommendation_meta"],
                "data_sources": recommendation["data_sources"],
            }
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/learning-recommendations/learning-path")
def create_learning_path(payload: LearningRecommendationRequest) -> dict[str, Any]:
    try:
        with get_db_connection() as conn:
            recommendation = _build_learning_recommendation_from_real_data(conn, payload)
            return {
                "user_id": payload.user_id,
                "target_job_id": payload.target_job_id,
                "weekly_plan": recommendation["weekly_plan"],
            }
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/learning-recommendations/expected-improvement")
def create_learning_expected_improvement(payload: LearningRecommendationRequest) -> dict[str, Any]:
    try:
        with get_db_connection() as conn:
            recommendation = _build_learning_recommendation_from_real_data(conn, payload)
            return {
                "user_id": payload.user_id,
                "target_job_id": payload.target_job_id,
                "expected_improvement": recommendation["expected_improvement"],
                "readiness_score": recommendation["gap_analysis"].get("readiness_score"),
                "top_gap_dimension": recommendation["gap_analysis"].get("top_gap_dimension"),
                "top_gap_dimension_name": recommendation["gap_analysis"].get("top_gap_dimension_name"),
            }
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/learning-recommendations/time-estimate")
def create_learning_time_estimate(payload: LearningRecommendationRequest) -> dict[str, Any]:
    try:
        with get_db_connection() as conn:
            recommendation = _build_learning_recommendation_from_real_data(conn, payload)
            return {
                "user_id": payload.user_id,
                "target_job_id": payload.target_job_id,
                "estimated_total_hours": recommendation["estimated_total_hours"],
                "target_weeks": payload.target_weeks or 4,
                "available_hours_per_week": payload.available_hours_per_week or 8,
                "weekly_hours": [
                    {
                        "week": plan["week"],
                        "estimated_hours": plan["estimated_hours"],
                        "task_count": len(plan.get("tasks", [])),
                    }
                    for plan in recommendation["weekly_plan"]
                ],
            }
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def _build_learning_recommendation_from_real_data(
    conn: Any,
    payload: LearningRecommendationRequest,
) -> dict[str, Any]:
    context = fetch_learning_context(conn, payload.user_id, payload.target_job_id)
    recommendation = build_learning_recommendation(
        context["user_profile"],
        context["job_requirement"],
        context["learning_resources"],
        available_hours_per_week=payload.available_hours_per_week,
        target_weeks=payload.target_weeks,
    )
    recommendation["data_sources"] = _learning_recommendation_data_sources(context)
    return recommendation


def _learning_recommendation_data_sources(context: dict[str, Any]) -> dict[str, Any]:
    return {
        "user_ability": "ability_radar latest snapshot",
        "user_skills": "resume_parsed.skills or resumes.parsed_data.skills",
        "job_requirement": "job_ability_requirements + jobs + job_skills + skills",
        "job_requirement_source": context["job_requirement"].get("ability_source"),
        "job_requirement_confidence": context["job_requirement"].get("ability_confidence"),
        "learning_resources": "learning_resources + interview_experiences + question_bank",
        "learning_resource_count": len(context.get("learning_resources", [])),
    }
def _create_interview_chat_session_for_user(
    user_id: int,
    target_job_title: str,
    request_id: str | None,
    interview_mode: str,
    client_ip: str | None,
) -> InterviewChatSessionSnapshot:
    normalized_target_job_title = _normalize_optional_text(target_job_title)
    if not normalized_target_job_title:
        raise ValueError("target_job_title 不能为空。")
    normalized_interview_mode = _normalize_optional_text(interview_mode) or "text"
    if normalized_interview_mode not in {"text", "voice"}:
        raise ValueError("interview_mode 仅支持 text 或 voice。")
    normalized_request_id = _normalize_optional_text(request_id) or f"chat_{uuid4().hex[:12]}"
    initial_phase = INTERVIEW_CHAT_PHASES[0]
    initial_question = _build_interview_chat_question(
        target_job_title=normalized_target_job_title,
        phase=initial_phase,
        question_order=1,
    )

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            _ensure_user_exists(cur, user_id)
            cur.execute(
                """
                INSERT INTO interview_sessions (
                    user_id, mode, is_pressure, current_stage, start_time, status, total_score, updated_at
                )
                VALUES (%s, %s, FALSE, %s, CURRENT_TIMESTAMP, 'in_progress', NULL, CURRENT_TIMESTAMP)
                RETURNING session_id
                """,
                (user_id, normalized_interview_mode, initial_phase),
            )
            inserted = cur.fetchone()
            if not inserted:
                raise RuntimeError("创建会话失败，请稍后重试。")
            session_id = int(inserted["session_id"])
            cur.execute(
                """
                INSERT INTO qa_records (
                    session_id, question_order, question_text, has_followup
                )
                VALUES (%s, 1, %s, FALSE)
                """,
                (session_id, initial_question),
            )
            _insert_interview_chat_operation_log(
                cur,
                operator_id=user_id,
                operator_type="job_seeker",
                action="agent_interview_chat_session_create",
                session_id=session_id,
                details={
                    "request_id": normalized_request_id,
                    "target_job_title": normalized_target_job_title,
                    "interview_mode": normalized_interview_mode,
                    "initial_phase": initial_phase,
                    "initial_question": initial_question,
                },
                client_ip=client_ip,
            )
            snapshot = _build_interview_chat_session_snapshot(
                cur,
                user_id=user_id,
                session_id=session_id,
                request_id_override=normalized_request_id,
                target_job_title_override=normalized_target_job_title,
            )
        conn.commit()
    return snapshot


def _submit_interview_chat_message_for_user(
    user_id: int,
    session_id: int,
    answer: str,
    client_ip: str | None,
) -> tuple[InterviewChatSessionSnapshot, str | None]:
    import logging
    logger = logging.getLogger(__name__)
    
    # 记录原始输入
    logger.info(f"[DEBUG] 收到面试回答 - session_id={session_id}, user_id={user_id}")
    logger.info(f"[DEBUG] 原始answer长度={len(answer)}, 内容预览={answer[:50] if len(answer) > 50 else answer}")
    
    normalized_answer = _normalize_optional_text(answer)
    if not normalized_answer:
        logger.warning(f"[DEBUG] 回答内容为空！原始answer='{answer}'")
        raise ValueError("回答内容不能为空，请输入你的答案后再提交。")
    
    logger.info(f"[DEBUG] 清理后answer长度={len(normalized_answer)}")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            session_row = _get_interview_chat_session_row(cur, user_id=user_id, session_id=session_id, for_update=True)
            session_status = str(session_row.get("status") or "")
            if session_status == "paused":
                raise RuntimeError("会话已暂停，请先执行 resume。")
            if session_status in {"completed", "failed"}:
                raise RuntimeError("会话已结束，请新建会话后继续。")

            metadata = _get_interview_chat_metadata(cur, user_id=user_id, session_id=session_id)
            request_id = metadata["request_id"]
            target_job_title = metadata["target_job_title"]

            pending_question_row = _get_pending_interview_chat_question(cur, session_id=session_id)
            if pending_question_row is None:
                raise RuntimeError("当前没有待回答的问题。请先完成当前问答，或点击'结束问答'生成报告。")
            question_order = int(pending_question_row["question_order"])
            phase = _phase_by_question_order(question_order)
            question_text = str(pending_question_row.get("question_text") or "")
            score = _score_interview_chat_answer(
                question=question_text,
                answer=normalized_answer,
                phase=phase,
                job_title=target_job_title,
            )
            feedback = _build_interview_chat_feedback(score=score, phase=phase)
            followup_focus = _build_interview_chat_followup_focus(
                answer=normalized_answer,
                phase=phase,
                score=score,
            )
            cur.execute(
                """
                UPDATE qa_records
                SET answer_text = %s,
                    score = %s,
                    feedback = %s
                WHERE qa_id = %s
                """,
                (normalized_answer, score, feedback, int(pending_question_row["qa_id"])),
            )

            total_answered = _count_answered_interview_chat_questions(cur, session_id=session_id)
            next_phase = _resolve_interview_chat_next_phase(total_answered, last_score=score)
            next_question: str | None = None
            if next_phase:
                next_question = _build_interview_chat_question(
                    target_job_title=target_job_title,
                    phase=next_phase,
                    question_order=total_answered + 1,
                    followup_focus=followup_focus,
                    previous_score=score,
                )
                cur.execute(
                    """
                    INSERT INTO qa_records (
                        session_id, question_order, question_text, has_followup
                    )
                    VALUES (%s, %s, %s, FALSE)
                    """,
                    (session_id, total_answered + 1, next_question),
                )
                cur.execute(
                    """
                    UPDATE interview_sessions
                    SET current_stage = %s,
                        status = 'in_progress',
                        updated_at = CURRENT_TIMESTAMP
                    WHERE session_id = %s
                    """,
                    (next_phase, session_id),
                )
            else:
                total_score = _compute_interview_chat_total_score(cur, session_id=session_id)
                cur.execute(
                    """
                    UPDATE interview_sessions
                    SET current_stage = 'completed',
                        total_score = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE session_id = %s
                    """,
                    (total_score, session_id),
                )
            _insert_interview_chat_operation_log(
                cur,
                operator_id=user_id,
                operator_type="job_seeker",
                action="agent_interview_chat_message",
                session_id=session_id,
                details={
                    "request_id": request_id,
                    "target_job_title": target_job_title,
                    "phase": phase,
                    "question_order": question_order,
                    "score": score,
                    "followup_focus": followup_focus,
                    "has_next_question": bool(next_question),
                },
                client_ip=client_ip,
            )
            snapshot = _build_interview_chat_session_snapshot(cur, user_id=user_id, session_id=session_id)
        conn.commit()
    return snapshot, next_question


def _operate_interview_chat_session_for_user(
    user_id: int,
    session_id: int,
    action: str,
    client_ip: str | None,
) -> tuple[InterviewChatSessionSnapshot, str, str | None]:
    normalized_action = _normalize_optional_text(action)
    if not normalized_action:
        raise ValueError("action 不能为空。")
    normalized_action = normalized_action.lower()
    if normalized_action not in {"hint", "skip", "redo", "pause", "resume", "finish"}:
        raise ValueError(f"不支持的 action：{action}")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            session_row = _get_interview_chat_session_row(cur, user_id=user_id, session_id=session_id, for_update=True)
            session_status = str(session_row.get("status") or "")
            metadata = _get_interview_chat_metadata(cur, user_id=user_id, session_id=session_id)
            request_id = metadata["request_id"]
            target_job_title = metadata["target_job_title"]
            action_message = ""
            next_question: str | None = None

            if normalized_action == "pause":
                if session_status == "paused":
                    raise RuntimeError("会话已处于暂停状态。")
                if session_status in {"completed", "failed"}:
                    raise RuntimeError("会话已结束，无法暂停。")
                cur.execute(
                    """
                    UPDATE interview_sessions
                    SET status = 'paused',
                        updated_at = CURRENT_TIMESTAMP
                    WHERE session_id = %s
                    """,
                    (session_id,),
                )
                action_message = "会话已暂停，可稍后继续。"

            elif normalized_action == "resume":
                if session_status != "paused":
                    raise RuntimeError("当前会话不在暂停状态。")
                cur.execute(
                    """
                    UPDATE interview_sessions
                    SET status = 'in_progress',
                        updated_at = CURRENT_TIMESTAMP
                    WHERE session_id = %s
                    """,
                    (session_id,),
                )
                action_message = "会话已恢复。"

            elif normalized_action == "hint":
                pending_question_row = _get_pending_interview_chat_question(cur, session_id=session_id)
                if pending_question_row is None:
                    raise RuntimeError("当前没有待回答问题。")
                hint_phase = _phase_by_question_order(int(pending_question_row["question_order"]))
                action_message = _build_interview_chat_hint(hint_phase, target_job_title)

            elif normalized_action == "skip":
                pending_question_row = _get_pending_interview_chat_question(cur, session_id=session_id)
                if pending_question_row is None:
                    raise RuntimeError("当前没有可跳过的问题。")
                question_order = int(pending_question_row["question_order"])
                phase = _phase_by_question_order(question_order)
                cur.execute(
                    """
                    UPDATE qa_records
                    SET answer_text = '[已跳过]',
                        score = 0,
                        feedback = '该问题已跳过，建议后续补充练习。'
                    WHERE qa_id = %s
                    """,
                    (int(pending_question_row["qa_id"]),),
                )
                total_answered = _count_answered_interview_chat_questions(cur, session_id=session_id)
                next_phase = _resolve_interview_chat_next_phase(total_answered)
                if next_phase:
                    next_question = _build_interview_chat_question(
                        target_job_title=target_job_title,
                        phase=next_phase,
                        question_order=total_answered + 1,
                    )
                    cur.execute(
                        """
                        INSERT INTO qa_records (
                            session_id, question_order, question_text, has_followup
                        )
                        VALUES (%s, %s, %s, FALSE)
                        """,
                        (session_id, total_answered + 1, next_question),
                    )
                    cur.execute(
                        """
                        UPDATE interview_sessions
                        SET current_stage = %s,
                            status = 'in_progress',
                            updated_at = CURRENT_TIMESTAMP
                        WHERE session_id = %s
                        """,
                        (next_phase, session_id),
                    )
                else:
                    total_score = _compute_interview_chat_total_score(cur, session_id=session_id)
                    cur.execute(
                        """
                        UPDATE interview_sessions
                        SET current_stage = 'completed',
                            total_score = %s,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE session_id = %s
                        """,
                        (total_score, session_id),
                    )
                action_message = f"已跳过当前问题（{phase}），请继续。"

            elif normalized_action == "redo":
                latest_answered_row = _get_latest_answered_interview_chat_question(cur, session_id=session_id)
                if latest_answered_row is None:
                    raise RuntimeError("暂无可重答的问题。")
                redo_order = int(latest_answered_row["question_order"])
                redo_phase = _phase_by_question_order(redo_order)
                cur.execute(
                    "DELETE FROM qa_records WHERE session_id = %s AND question_order > %s",
                    (session_id, redo_order),
                )
                cur.execute(
                    """
                    UPDATE qa_records
                    SET answer_text = NULL,
                        score = NULL,
                        feedback = NULL,
                        followup_answer = NULL
                    WHERE qa_id = %s
                    """,
                    (int(latest_answered_row["qa_id"]),),
                )
                cur.execute(
                    """
                    UPDATE interview_sessions
                    SET status = 'in_progress',
                        current_stage = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE session_id = %s
                    """,
                    (redo_phase, session_id),
                )
                next_question = str(latest_answered_row["question_text"])
                action_message = "已回到上一题，请重新作答。"

            else:
                answered_count = _count_answered_interview_chat_questions(cur, session_id=session_id)
                if answered_count <= 0:
                    raise RuntimeError("至少完成一轮问答后才能结束会话。")
                total_score = _compute_interview_chat_total_score(cur, session_id=session_id)
                cur.execute(
                    """
                    UPDATE interview_sessions
                    SET status = 'finalizing',
                        current_stage = 'completed',
                        end_time = COALESCE(end_time, CURRENT_TIMESTAMP),
                        total_score = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE session_id = %s
                    """,
                    (total_score, session_id),
                )
                action_message = "会话已结束，可继续执行 finalize 生成完整报告。"

            _insert_interview_chat_operation_log(
                cur,
                operator_id=user_id,
                operator_type="job_seeker",
                action=f"agent_interview_chat_action_{normalized_action}",
                session_id=session_id,
                details={
                    "request_id": request_id,
                    "target_job_title": target_job_title,
                    "action": normalized_action,
                    "action_message": action_message,
                    "has_next_question": bool(next_question),
                },
                client_ip=client_ip,
            )
            snapshot = _build_interview_chat_session_snapshot(cur, user_id=user_id, session_id=session_id)
        conn.commit()
    return snapshot, action_message, next_question


def _get_interview_chat_session_for_user(user_id: int, session_id: int) -> InterviewChatSessionSnapshot:
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            snapshot = _build_interview_chat_session_snapshot(cur, user_id=user_id, session_id=session_id)
    return snapshot

def _load_interview_chat_stream_state(user_id: int, session_id: int) -> dict[str, Any]:
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            snapshot = _build_interview_chat_session_snapshot(cur, user_id=user_id, session_id=session_id)
    event_id = _compute_interview_chat_stream_event_id(snapshot)
    return {
        "event_id": event_id,
        "session_snapshot": snapshot,
    }


def _compute_interview_chat_stream_event_id(snapshot: InterviewChatSessionSnapshot) -> str:
    payload = snapshot.model_dump(
        mode="json",
        include={
            "session_id",
            "status",
            "current_stage",
            "total_answered",
            "total_questions",
            "pending_question_order",
            "can_finalize",
            "ended_at",
            "latest_feedback",
            "messages",
        },
    )
    digest = hashlib.sha1(
        json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return f"{snapshot.session_id}:{digest[:20]}"


def _encode_sse_event(
    event: str,
    data: dict[str, Any],
    event_id: str | None = None,
    retry_ms: int | None = None,
) -> str:
    lines: list[str] = []
    if event_id:
        lines.append(f"id: {event_id}")
    if retry_ms is not None:
        lines.append(f"retry: {int(retry_ms)}")
    lines.append(f"event: {event}")
    serialized = json.dumps(data, ensure_ascii=False)
    for line in serialized.splitlines():
        lines.append(f"data: {line}")
    if not serialized:
        lines.append("data: {}")
    return "\n".join(lines) + "\n\n"


def _encode_sse_comment(comment: str) -> str:
    normalized = (comment or "").replace("\n", " ").strip() or "keepalive"
    return f": {normalized}\n\n"


def _finalize_interview_chat_session_for_user(
    user_id: int,
    session_id: int,
    role_type: str,
    client_ip: str | None,
) -> InterviewChatReportResponse:
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            session_row = _get_interview_chat_session_row(cur, user_id=user_id, session_id=session_id, for_update=True)
            session_status = str(session_row.get("status") or "")
            if session_status == "paused":
                raise RuntimeError("会话处于暂停状态，请先 resume 再 finalize。")
            existing_report_payload = _query_interview_chat_report_payload(cur, user_id=user_id, session_id=session_id)
            if session_status == "completed" and existing_report_payload is not None:
                return InterviewChatReportResponse.model_validate(existing_report_payload)

            metadata = _get_interview_chat_metadata(cur, user_id=user_id, session_id=session_id)
            request_id = metadata["request_id"]
            target_job_title = metadata["target_job_title"]
            question_rows = _list_interview_chat_questions(cur, session_id=session_id)
            interview_session_payload = _build_interview_session_payload_from_chat(
                user_id=user_id,
                session_id=session_id,
                target_job_title=target_job_title,
                session_row=session_row,
                question_rows=question_rows,
            )
            validate_with_schema(interview_session_payload, "interview-session-record.v1.schema.json")

            from algorithms.agents.diagnosis.service import build_diagnosis_report
            from algorithms.agents.planner.service import build_learning_path

            diagnosis_payload = build_diagnosis_report(
                interview_session=interview_session_payload,
                user_id=str(user_id),
                target_job_title=target_job_title,
                request_id=request_id,
            )
            validate_with_schema(diagnosis_payload, "diagnosis-report.v1.schema.json")
            learning_path_payload = build_learning_path(
                diagnosis_report=diagnosis_payload,
                user_id=str(user_id),
                target_job_title=target_job_title,
                request_id=request_id,
            )
            validate_with_schema(learning_path_payload, "learning-path.v1.schema.json")

            workflow_payload = {
                "request_id": request_id,
                "status": "ok",
                "user_id": str(user_id),
                "target_job_title": target_job_title,
                "started_at": interview_session_payload["started_at"],
                "interview_session": interview_session_payload,
                "diagnosis_report": diagnosis_payload,
                "learning_path": learning_path_payload,
                "errors": [],
                "observability": {
                    "request_id": request_id,
                    "source": "interview_chat",
                    "session_id": session_id,
                    "node_timings_ms": {},
                    "retry_logs": [],
                },
            }

            total_score = _to_float_or_none(interview_session_payload.get("overall_score")) or 0.0
            report_db_id = _persist_interview_report(cur, user_id, session_id, diagnosis_payload)
            plan_db_id = _persist_learning_plan(cur, user_id, diagnosis_payload, learning_path_payload)
            cur.execute(
                """
                UPDATE interview_sessions
                SET status = 'completed',
                    current_stage = 'completed',
                    end_time = COALESCE(end_time, CURRENT_TIMESTAMP),
                    total_score = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE session_id = %s
                """,
                (total_score, session_id),
            )
            _insert_interview_chat_operation_log(
                cur,
                operator_id=user_id,
                operator_type=role_type or "job_seeker",
                action="agent_interview_chat_finalize",
                session_id=session_id,
                details={
                    "request_id": request_id,
                    "target_job_title": target_job_title,
                    "status": "ok",
                    "workflow_payload": workflow_payload,
                    "persisted_refs": {
                        "report_id": report_db_id,
                        "plan_id": plan_db_id,
                    },
                },
                client_ip=client_ip,
            )
        conn.commit()
    return InterviewChatReportResponse.model_validate({**workflow_payload, "session_id": session_id})


def _get_interview_chat_report_for_user(user_id: int, session_id: int) -> InterviewChatReportResponse:
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            payload = _query_interview_chat_report_payload(cur, user_id=user_id, session_id=session_id)
    if payload is None:
        raise LookupError("当前会话暂无报告，请先执行 finalize。")
    return InterviewChatReportResponse.model_validate(payload)


def _get_interview_chat_session_row(
    cur: Any,
    user_id: int,
    session_id: int,
    for_update: bool,
) -> dict[str, Any]:
    lock_fragment = "FOR UPDATE" if for_update else ""
    cur.execute(
        f"""
        SELECT session_id, user_id, mode, current_stage, start_time, end_time, status, total_score
        FROM interview_sessions
        WHERE session_id = %s
          AND user_id = %s
          AND deleted_at IS NULL
        LIMIT 1
        {lock_fragment}
        """,
        (session_id, user_id),
    )
    row = cur.fetchone()
    if not row:
        raise LookupError("会话不存在或无权限访问。")
    return row


def _list_interview_chat_questions(cur: Any, session_id: int) -> list[dict[str, Any]]:
    cur.execute(
        """
        SELECT qa_id, question_order, question_text, answer_text, score, feedback, created_at
        FROM qa_records
        WHERE session_id = %s
        ORDER BY question_order ASC
        """,
        (session_id,),
    )
    return list(cur.fetchall())


def _get_pending_interview_chat_question(cur: Any, session_id: int) -> dict[str, Any] | None:
    cur.execute(
        """
        SELECT qa_id, question_order, question_text, created_at
        FROM qa_records
        WHERE session_id = %s
          AND (answer_text IS NULL OR BTRIM(answer_text) = '')
        ORDER BY question_order ASC
        LIMIT 1
        """,
        (session_id,),
    )
    return cur.fetchone()


def _get_latest_answered_interview_chat_question(cur: Any, session_id: int) -> dict[str, Any] | None:
    cur.execute(
        """
        SELECT qa_id, question_order, question_text, answer_text, score, feedback, created_at
        FROM qa_records
        WHERE session_id = %s
          AND answer_text IS NOT NULL
          AND BTRIM(answer_text) <> ''
        ORDER BY question_order DESC
        LIMIT 1
        """,
        (session_id,),
    )
    return cur.fetchone()


def _count_answered_interview_chat_questions(cur: Any, session_id: int) -> int:
    cur.execute(
        """
        SELECT COUNT(1) AS total
        FROM qa_records
        WHERE session_id = %s
          AND answer_text IS NOT NULL
          AND BTRIM(answer_text) <> ''
        """,
        (session_id,),
    )
    row = cur.fetchone() or {}
    return int(row.get("total") or 0)


def _compute_interview_chat_total_score(cur: Any, session_id: int) -> float:
    cur.execute(
        """
        SELECT AVG(score) AS avg_score
        FROM qa_records
        WHERE session_id = %s
          AND score IS NOT NULL
        """,
        (session_id,),
    )
    row = cur.fetchone() or {}
    avg_score = _to_float_or_none(row.get("avg_score"))
    return round(avg_score or 0.0, 1)


def _resolve_interview_chat_next_phase(
    answered_count: int,
    last_score: float = 0.0,
) -> str | None:
    """
    根据已答题数和上一题分数动态决定下一阶段
    
    规则：
    - 至少5题，最多10题
    - 如果分数<60且未到10题 → 继续追问（follow_up）
    - 如果分数>=60且完成4个基础阶段 → 结束
    - 如果分数>=85 → 可以提前到7题结束
    """
    # 未达到最少题数，必须继续
    if answered_count < INTERVIEW_CHAT_MIN_QUESTIONS:
        if answered_count < len(INTERVIEW_CHAT_PHASES):
            return INTERVIEW_CHAT_PHASES[answered_count]
        else:
            # 基础阶段已完成，进入追问阶段
            followup_num = answered_count - len(INTERVIEW_CHAT_PHASES) + 1
            return f"follow_up_{followup_num}"
    
    # 已达到最多题数，强制结束
    if answered_count >= INTERVIEW_CHAT_MAX_QUESTIONS:
        return None
    
    # 在5-10题之间，根据分数决定
    if last_score < 60.0:
        # 低分，需要继续追问细节
        if answered_count < len(INTERVIEW_CHAT_PHASES):
            return INTERVIEW_CHAT_PHASES[answered_count]
        else:
            followup_num = answered_count - len(INTERVIEW_CHAT_PHASES) + 1
            if followup_num <= 3:  # 最多3个追问
                return f"follow_up_{followup_num}"
            return None
    elif last_score >= 85.0 and answered_count >= 7:
        # 高分且已答7题以上，可以提前结束
        return None
    else:
        # 中等分数，继续到下一个基础阶段或结束
        if answered_count < len(INTERVIEW_CHAT_PHASES):
            return INTERVIEW_CHAT_PHASES[answered_count]
        return None


def _phase_by_question_order(question_order: int) -> str:
    if question_order <= 1:
        return INTERVIEW_CHAT_PHASES[0]
    if question_order <= len(INTERVIEW_CHAT_PHASES):
        return INTERVIEW_CHAT_PHASES[question_order - 1]
    # 追问阶段
    followup_num = question_order - len(INTERVIEW_CHAT_PHASES)
    return f"follow_up_{followup_num}"


def _get_interview_chat_metadata(cur: Any, user_id: int, session_id: int) -> dict[str, str]:
    cur.execute(
        """
        SELECT details
        FROM operation_logs
        WHERE operator_id = %s
          AND target_type = 'interview_chat_session'
          AND target_id = %s
          AND action IN ('agent_interview_chat_session_create', 'agent_interview_chat_finalize')
        ORDER BY created_at DESC, log_id DESC
        LIMIT 1
        """,
        (user_id, session_id),
    )
    row = cur.fetchone() or {}
    details = _json_dict(row.get("details"))
    workflow_payload = _json_dict(details.get("workflow_payload"))
    request_id = (
        _normalize_optional_text(str(details.get("request_id") or ""))
        or _normalize_optional_text(str(workflow_payload.get("request_id") or ""))
        or f"chat_{session_id}"
    )
    target_job_title = (
        _normalize_optional_text(str(details.get("target_job_title") or ""))
        or _normalize_optional_text(str(workflow_payload.get("target_job_title") or ""))
        or "目标岗位"
    )
    return {
        "request_id": request_id,
        "target_job_title": target_job_title,
    }


def _build_interview_chat_session_snapshot(
    cur: Any,
    user_id: int,
    session_id: int,
    request_id_override: str | None = None,
    target_job_title_override: str | None = None,
) -> InterviewChatSessionSnapshot:
    session_row = _get_interview_chat_session_row(cur, user_id=user_id, session_id=session_id, for_update=False)
    metadata = _get_interview_chat_metadata(cur, user_id=user_id, session_id=session_id)
    request_id = request_id_override or metadata["request_id"]
    target_job_title = target_job_title_override or metadata["target_job_title"]
    question_rows = _list_interview_chat_questions(cur, session_id=session_id)

    messages: list[dict[str, Any]] = []
    answered_count = 0
    pending_question_order: int | None = None
    latest_feedback: dict[str, Any] | None = None
    for row in question_rows:
        question_order = int(row.get("question_order") or 0)
        phase = _phase_by_question_order(question_order or 1)
        question_timestamp = _to_iso_datetime(row.get("created_at")) or _iso_now()
        question_text = _normalize_optional_text(row.get("question_text"))
        if question_text:
            messages.append(
                {
                    "role": "interviewer",
                    "content": question_text,
                    "timestamp": question_timestamp,
                    "phase": phase,
                    "question_order": question_order,
                }
            )
        answer_text = _normalize_optional_text(row.get("answer_text"))
        if answer_text:
            answered_count += 1
            messages.append(
                {
                    "role": "candidate",
                    "content": answer_text,
                    "timestamp": question_timestamp,
                    "phase": phase,
                    "question_order": question_order,
                }
            )
            feedback_text = _normalize_optional_text(row.get("feedback"))
            score = _to_float_or_none(row.get("score"))
            if feedback_text:
                messages.append(
                    {
                        "role": "system",
                        "content": f"本轮反馈：{feedback_text}",
                        "timestamp": question_timestamp,
                        "phase": phase,
                        "question_order": question_order,
                    }
                )
                latest_feedback = {
                    "score": score,
                    "feedback": feedback_text,
                    "dimension_hint": _build_interview_chat_dimension_hint(phase),
                }
        elif pending_question_order is None:
            pending_question_order = question_order
    can_finalize = answered_count >= 3 and str(session_row.get("status") or "") in INTERVIEW_CHAT_FINALIZABLE_SESSION_STATUSES
    return InterviewChatSessionSnapshot.model_validate(
        {
            "session_id": int(session_row["session_id"]),
            "request_id": request_id,
            "user_id": str(user_id),
            "target_job_title": target_job_title,
            "status": str(session_row.get("status") or "in_progress"),
            "interview_mode": str(session_row.get("mode") or "text"),
            "current_stage": str(session_row.get("current_stage") or "self_intro"),
            "started_at": _to_iso_datetime(session_row.get("start_time")),
            "ended_at": _to_iso_datetime(session_row.get("end_time")),
            "total_answered": answered_count,
            "total_questions": len(question_rows),
            "can_finalize": can_finalize,
            "pending_question_order": pending_question_order,
            "messages": messages,
            "latest_feedback": latest_feedback,
        }
    )


def _query_interview_chat_report_payload(cur: Any, user_id: int, session_id: int) -> dict[str, Any] | None:
    cur.execute(
        """
        SELECT details
        FROM operation_logs
        WHERE operator_id = %s
          AND target_type = 'interview_chat_session'
          AND target_id = %s
          AND action = 'agent_interview_chat_finalize'
        ORDER BY created_at DESC, log_id DESC
        LIMIT 1
        """,
        (user_id, session_id),
    )
    row = cur.fetchone()
    if not row:
        return None
    details = _json_dict(row.get("details"))
    workflow_payload = _json_dict(details.get("workflow_payload"))
    if not workflow_payload:
        return None
    workflow_payload["session_id"] = session_id
    return workflow_payload


def _build_interview_session_payload_from_chat(
    user_id: int,
    session_id: int,
    target_job_title: str,
    session_row: dict[str, Any],
    question_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    question_records: list[dict[str, Any]] = []
    transcript: list[dict[str, Any]] = []
    for row in question_rows:
        question_text = _normalize_optional_text(row.get("question_text"))
        answer_text = _normalize_optional_text(row.get("answer_text"))
        if not question_text or not answer_text:
            continue
        question_order = int(row.get("question_order") or 0)
        phase = _phase_by_question_order(question_order)
        timestamp = _to_iso_datetime(row.get("created_at")) or _iso_now()
        score = _to_float_or_none(row.get("score"))
        if score is None:
            score = _score_interview_chat_answer(
                question=question_text,
                answer=answer_text,
                phase=phase,
                job_title=target_job_title,
            )
        feedback = _normalize_optional_text(row.get("feedback")) or _build_interview_chat_feedback(score=score, phase=phase)
        question_records.append(
            {
                "question_id": f"q_{session_id}_{question_order}",
                "phase": phase,
                "question": question_text,
                "answer": answer_text,
                "score": round(score, 1),
                "feedback": feedback,
                "asked_at": timestamp,
                "answered_at": timestamp,
            }
        )
        transcript.append(
            {"speaker": "interviewer", "content": question_text, "timestamp": timestamp}
        )
        transcript.append(
            {"speaker": "candidate", "content": answer_text, "timestamp": timestamp}
        )
    if not question_records:
        raise RuntimeError("至少完成一轮问答后才能生成报告。")
    overall_score = round(
        sum(float(record["score"]) for record in question_records) / max(len(question_records), 1),
        1,
    )
    return {
        "session_id": f"sess_chat_{session_id}",
        "user_id": str(user_id),
        "target_job_title": target_job_title,
        "interview_mode": str(session_row.get("mode") or "text"),
        "difficulty": _resolve_chat_session_difficulty(question_records),
        "started_at": _to_iso_datetime(session_row.get("start_time")) or _iso_now(),
        "ended_at": _to_iso_datetime(session_row.get("end_time")) or _iso_now(),
        "question_records": question_records,
        "transcript": transcript,
        "overall_score": overall_score,
        "dimension_scores": _build_dimension_scores_from_chat_records(question_records),
    }


def _resolve_chat_session_difficulty(question_records: list[dict[str, Any]]) -> str:
    if any(record.get("phase") == "pressure_simulation" for record in question_records):
        return "hard"
    if len(question_records) >= 3:
        return "medium"
    return "easy"


def _build_dimension_scores_from_chat_records(question_records: list[dict[str, Any]]) -> dict[str, float]:
    baseline = {
        "professional_skill": 72.0,
        "project_experience": 72.0,
        "communication": 72.0,
        "learning_ability": 72.0,
        "pressure_resistance": 72.0,
    }
    phase_to_dimension = {
        "self_intro": "communication",
        "skill_probe": "professional_skill",
        "project_deep_dive": "project_experience",
        "pressure_simulation": "pressure_resistance",
    }
    for record in question_records:
        phase = str(record.get("phase") or "")
        score = _to_float_or_none(record.get("score")) or 0.0
        dimension = phase_to_dimension.get(phase)
        if dimension is not None:
            baseline[dimension] = round((baseline[dimension] + score) / 2, 1)
        baseline["learning_ability"] = round((baseline["learning_ability"] + score * 0.6) / 1.6, 1)
    for key, value in baseline.items():
        baseline[key] = round(max(min(value, 100.0), 0.0), 1)
    return baseline

def _build_interview_chat_followup_focus(answer: str, phase: str, score: float) -> str | None:
    normalized_answer = _normalize_optional_text(answer)
    if not normalized_answer:
        return None
    lowered_answer = normalized_answer.lower()
    has_metric = bool(re.search(r"\d", normalized_answer))
    has_action = any(
        keyword in lowered_answer
        for keyword in ("负责", "主导", "设计", "优化", "落地", "排查", "推进", "实现", "owner", "led", "implemented")
    )
    has_result = any(
        keyword in lowered_answer
        for keyword in ("结果", "收益", "指标", "提升", "降低", "复盘", "impact", "result", "metric")
    )
    if phase == "self_intro":
        if not has_action:
            return "你在岗位场景中的具体职责与关键行动"
        if not has_metric:
            return "可量化成果（如效率提升、成本下降、交付提速）"
        if score < INTERVIEW_CHAT_FOLLOWUP_SCORE_THRESHOLD:
            return "与你目标岗位最相关的一段项目证据"
        return "可迁移的方法论与后续成长目标"
    if phase == "skill_probe":
        if not has_action:
            return "关键技术决策、方案取舍与最终落地路径"
        if not has_metric:
            return "上线后的性能/稳定性指标与验证方式"
        if score < INTERVIEW_CHAT_FOLLOWUP_SCORE_THRESHOLD:
            return "风险控制与回滚预案"
        return "方案在团队内的沉淀方式与复用价值"
    if phase == "project_deep_dive":
        if not has_result:
            return "业务结果、量化影响与关键复盘"
        if not has_action:
            return "你个人负责的核心难点与突破动作"
        if score < INTERVIEW_CHAT_FOLLOWUP_SCORE_THRESHOLD:
            return "失败案例与避免再次发生的机制"
        return "可复制的方法论与边界条件"
    if not has_action:
        return "高压场景下的应急分工、同步节奏与升级路径"
    if not has_result:
        return "止血优先级、定位路径与复盘闭环"
    if score < INTERVIEW_CHAT_FOLLOWUP_SCORE_THRESHOLD:
        return "跨团队沟通冲突时的决策依据与推动方式"
    return "机制化演练与风险预警方案"


def _build_interview_chat_question(
    target_job_title: str,
    phase: str,
    question_order: int,
    followup_focus: str | None = None,
    previous_score: float | None = None,
) -> str:
    """
    动态生成面试问题

    根据阶段、分数和追问重点生成针对性问题
    """
    # 基础4题（固定模板）
    if phase == "self_intro":
        base_question = f"第 {question_order} 题：请做一个 1 分钟自我介绍，并说明你与'{target_job_title}'最相关的一段经历。"
    elif phase == "skill_probe":
        base_question = f"第 {question_order} 题：针对'{target_job_title}'的核心技术栈，请举一个你亲自落地的方案，并说明效果指标。"
    elif phase == "project_deep_dive":
        base_question = f"第 {question_order} 题：挑一个代表性项目，详细说明问题定位、方案取舍、落地结果与复盘。"
    elif phase == "pressure_simulation":
        base_question = f"第 {question_order} 题：模拟线上突发故障场景，你会如何在高压下组织排障与沟通？"
    # 追问阶段（第5-10题）
    elif phase.startswith("follow_up_"):
        followup_num = phase.replace("follow_up_", "")

        # 根据上一题分数决定追问方向
        if previous_score is not None and previous_score < 60.0:
            # 低分追问：深入细节
            if followup_num == "1":
                base_question = f"第 {question_order} 题（追问）：刚才的回答不够具体，请补充一个你在实际工作中的详细案例，包括具体的技术方案和实施步骤。"
            elif followup_num == "2":
                base_question = f"第 {question_order} 题（深度追问）：请详细说明这个方案中遇到的最大技术挑战是什么，你是如何解决的，最终的效果数据如何？"
            else:
                base_question = f"第 {question_order} 题（终极追问）：如果让你重新设计这个方案，你会做哪些改进？请从架构设计、性能优化、可维护性三个维度分析。"
        elif previous_score is not None and previous_score < 78.0:
            # 中等分数追问：补充遗漏点
            if followup_num == "1":
                base_question = f"第 {question_order} 题（补充）：你的回答缺少量化数据，请补充这个项目带来的具体业务价值（如性能提升百分比、成本降低幅度等）。"
            elif followup_num == "2":
                base_question = f"第 {question_order} 题（扩展）：请说明这个方案在团队内的推广情况，以及你沉淀了哪些可复用的方法论。"
            else:
                base_question = f"第 {question_order} 题（综合）：结合'{target_job_title}'的岗位要求，请说明你的技术栈还有哪些需要提升的地方，以及你的学习计划。"
        else:
            # 高分延伸：考察广度和深度
            if followup_num == "1":
                base_question = f"第 {question_order} 题（延伸）：你的方案很完整，请问在更大规模的用户量级下（如10倍流量），这个架构需要做哪些调整？"
            elif followup_num == "2":
                base_question = f"第 {question_order} 题（拔高）：从技术负责人的角度，请说明如何建立这个领域的技术标准和质量体系。"
            else:
                base_question = f"第 {question_order} 题（前瞻）：展望未来1-2年，你认为这个技术领域会出现哪些新的趋势和挑战？你准备如何应对？"
    else:
        base_question = f"第 {question_order} 题：请继续分享与'{target_job_title}'相关的其他项目经验或技术思考。"

    # 如果有特定的追问重点，附加到问题中
    normalized_focus = _normalize_optional_text(followup_focus)
    if not normalized_focus:
        return base_question
    if previous_score is not None and previous_score < INTERVIEW_CHAT_FOLLOWUP_SCORE_THRESHOLD:
        return f"{base_question}（追问重点：请补充 {normalized_focus}。）"
    return f"{base_question}（延伸：可顺带说明 {normalized_focus}。）"


def _build_interview_chat_hint(phase: str, target_job_title: str) -> str:
    if phase == "self_intro":
        return f"提示：按“背景-任务-行动-结果”组织，重点突出你与 {target_job_title} 的匹配证据。"
    if phase == "skill_probe":
        return "提示：回答时包含“目标指标、技术方案、验证结果”三部分。"
    if phase == "project_deep_dive":
        return "提示：强调你个人贡献、关键决策依据和最终量化收益。"
    return "提示：先止血再定位，说明优先级、协作对象和回报节奏。"


def _score_interview_chat_answer(
    question: str,
    answer: str,
    phase: str,
    job_title: str = "后端开发",
) -> float:
    """
    严格评分函数 - 集成ReviewAgent进行四维度评分

    核心改进：
    1. 使用ReviewAgent进行真正的智能评分（语义相似度+关键词匹配）
    2. 熔断机制：检测到无效回答直接返回0-10分
    3. 不再基于长度打分，而是基于内容质量
    """
    try:
        # 导入ReviewAgent
        from algorithms.agents.reviewer.service import get_review_agent

        review_agent = get_review_agent()

        # 同步调用ReviewAgent进行评估
        import asyncio

        try:
            loop = asyncio.get_running_loop()
            # 如果已有事件循环，创建新线程运行
            report = asyncio.run_coroutine_threadsafe(
                review_agent.evaluate_answer(
                    question=question,
                    user_answer=answer,
                    job_title=job_title,
                ),
                loop,
            ).result(timeout=30)  # 30秒超时
        except RuntimeError:
            # 没有运行中的事件循环，直接运行
            report = asyncio.run(
                review_agent.evaluate_answer(
                    question=question,
                    user_answer=answer,
                    job_title=job_title,
                )
            )

        # 返回总分（0-100）
        return report.total_score

    except Exception as e:
        # 降级处理：如果ReviewAgent失败，使用简单的规则评分
        logger.warning(f"ReviewAgent评分失败，使用降级策略: {e}")
        return _fallback_score(question, answer, phase)


def _fallback_score(question: str, answer: str, phase: str) -> float:
    """
    降级评分函数 - 当ReviewAgent不可用时使用

    严格的规则-based评分：
    - 检测乱码/重复字符 → 0-5分
    - 检测纯数字/无意义 → 0-5分
    - 检测过短回答 → 0-10分
    - 其他 → 10-30分（严格控制分数范围）
    """
    import re

    cleaned = answer.strip()

    # 1. 检测过短回答（<10字符）→ 0-5分
    if len(cleaned) < 10:
        return 5.0

    # 2. 检测重复字符过多（如"把把把把把"、"aaaaaa"）→ 0-5分
    unique_chars = len(set(cleaned))
    repetition_ratio = unique_chars / len(cleaned) if len(cleaned) > 0 else 0
    if repetition_ratio < 0.2:
        return 3.0

    # 3. 检测纯数字序列（如"4444"、"123456"）→ 0-5分
    digits_only = re.sub(r'[\d\s]+', '', cleaned)
    if len(digits_only) < 5:
        return 5.0

    # 4. 检测无意义内容（纯标点、纯语气词）→ 0-10分
    meaningful = re.sub(r'[\s\W\d]', '', cleaned)
    meaningless_words = ['哈哈', '呵呵', '嗯嗯', '啊啊', '好的', '不知道', '随便']
    if cleaned in meaningless_words or len(meaningful) < 5:
        return 8.0

    # 5. 检测是否包含问题中的关键词 → 15-30分
    question_keywords = set(re.findall(r'[\u4e00-\u9fff]{2,4}', question))
    answer_words = set(re.findall(r'[\u4e00-\u9fff]{2,4}', cleaned))
    overlap = question_keywords & answer_words
    keyword_score = min(len(overlap) * 5, 15)

    # 6. 基础分（有实质内容但不够专业）→ 15-25分
    base_score = 15.0 + keyword_score

    # 严格控制分数上限为30分（降级模式下不给高分）
    return round(min(base_score, 30.0), 1)


def _build_interview_chat_feedback(score: float, phase: str) -> str:
    if score >= 85:
        return "回答结构完整、证据充分，保持当前表达节奏。"
    if score >= 75:
        return "回答较完整，建议补充更多可量化结果和决策依据。"
    if score >= 65:
        return "核心要点已覆盖，建议按“问题-行动-结果”进一步收敛表达。"
    if phase == "self_intro":
        return "建议先聚焦岗位相关经历，再补充你的具体贡献与结果。"
    return "建议补充关键细节与业务结果，提升回答说服力。"


def _build_interview_chat_dimension_hint(phase: str) -> str:
    if phase == "self_intro":
        return "沟通表达"
    if phase == "skill_probe":
        return "专业技能"
    if phase == "project_deep_dive":
        return "项目经验"
    return "抗压能力"


def _insert_interview_chat_operation_log(
    cur: Any,
    operator_id: int,
    operator_type: str,
    action: str,
    session_id: int,
    details: dict[str, Any],
    client_ip: str | None,
) -> None:
    cur.execute(
        """
        INSERT INTO operation_logs (
            operator_id, operator_type, action, target_type, target_id, details, ip_address, created_at
        )
        VALUES (%s, %s, %s, 'interview_chat_session', %s, %s::jsonb, %s, CURRENT_TIMESTAMP)
        """,
        (
            operator_id,
            operator_type,
            action,
            session_id,
            json.dumps(details, ensure_ascii=False),
            client_ip,
        ),
    )


def _query_interview_workflow_history(
    cur: Any,
    user_id: int,
    page: int,
    page_size: int,
) -> tuple[list[InterviewWorkflowHistoryItem], int]:
    offset = (page - 1) * page_size
    cur.execute(
        """
        SELECT COUNT(1) AS total
        FROM operation_logs
        WHERE operator_id = %s
          AND action = 'agent_interview_workflow_invoke'
          AND target_type = 'interview_workflow'
        """,
        (user_id,),
    )
    total_row = cur.fetchone() or {}
    total = int(total_row.get("total") or 0)

    cur.execute(
        """
        SELECT log_id, created_at, details
        FROM operation_logs
        WHERE operator_id = %s
          AND action = 'agent_interview_workflow_invoke'
          AND target_type = 'interview_workflow'
        ORDER BY created_at DESC, log_id DESC
        LIMIT %s OFFSET %s
        """,
        (user_id, page_size, offset),
    )
    rows = cur.fetchall()

    items: list[InterviewWorkflowHistoryItem] = []
    for row in rows:
        log_id = int(row.get("log_id") or 0)
        invoked_at = _to_iso_datetime(row.get("created_at"))
        details = _json_dict(row.get("details"))
        item = _build_interview_workflow_history_item(
            details=details,
            user_id=user_id,
            invoked_at=invoked_at,
            fallback_request_id=f"history_log_{log_id}",
        )
        if item is not None:
            items.append(item)
    return items, total


def _build_interview_workflow_history_item(
    details: dict[str, Any],
    user_id: int,
    invoked_at: str | None,
    fallback_request_id: str,
) -> InterviewWorkflowHistoryItem | None:
    payload = _json_dict(details.get("workflow_payload"))
    observability_payload = payload.get("observability")
    if not isinstance(observability_payload, dict):
        observability_payload = {}
    if "failed_node" in details and "failed_node" not in observability_payload:
        observability_payload["failed_node"] = details.get("failed_node")
    if "node_timings_ms" in details and "node_timings_ms" not in observability_payload:
        observability_payload["node_timings_ms"] = details.get("node_timings_ms")
    if "retry_logs" in details and "retry_logs" not in observability_payload:
        observability_payload["retry_logs"] = details.get("retry_logs")

    errors = payload.get("errors")
    if not isinstance(errors, list):
        errors = []
    normalized_errors = [str(item).strip() for item in errors if str(item).strip()]

    interview_session = payload.get("interview_session")
    if not isinstance(interview_session, dict):
        interview_session = None
    diagnosis_report = payload.get("diagnosis_report")
    if not isinstance(diagnosis_report, dict):
        diagnosis_report = None
    learning_path = payload.get("learning_path")
    if not isinstance(learning_path, dict):
        learning_path = None

    request_id = (
        _normalize_optional_text(str(payload.get("request_id") or ""))
        or _normalize_optional_text(str(details.get("request_id") or ""))
        or fallback_request_id
    )
    status = (
        _normalize_optional_text(str(payload.get("status") or ""))
        or _normalize_optional_text(str(details.get("status") or ""))
        or "partial"
    )
    target_job_title = (
        _normalize_optional_text(str(payload.get("target_job_title") or ""))
        or _normalize_optional_text(str(details.get("target_job_title") or ""))
        or "未知岗位"
    )
    started_at = _normalize_optional_text(str(payload.get("started_at") or "")) or invoked_at or ""
    user_id_text = _normalize_optional_text(str(payload.get("user_id") or "")) or str(user_id)
    if not started_at:
        return None

    return InterviewWorkflowHistoryItem(
        request_id=request_id,
        status=status,
        user_id=user_id_text,
        target_job_title=target_job_title,
        started_at=started_at,
        interview_session=interview_session,
        diagnosis_report=diagnosis_report,
        learning_path=learning_path,
        errors=normalized_errors,
        observability=observability_payload or None,
        invoked_at=invoked_at,
    )

def _persist_interview_workflow_result_safe(
    result: InterviewWorkflowResponse,
    current_user: dict[str, Any],
    client_ip: str | None,
) -> str | None:
    try:
        _persist_interview_workflow_result(result, current_user=current_user, client_ip=client_ip)
    except Exception as exc:
        return f"智能体编排结果落库失败：{exc}"
    return None

def _validate_interview_workflow_contracts(result: InterviewWorkflowResponse) -> None:
    if isinstance(result.interview_session, dict):
        validate_with_schema(result.interview_session, "interview-session-record.v1.schema.json")
    if isinstance(result.diagnosis_report, dict):
        validate_with_schema(result.diagnosis_report, "diagnosis-report.v1.schema.json")
    if isinstance(result.learning_path, dict):
        validate_with_schema(result.learning_path, "learning-path.v1.schema.json")
def _validate_interview_chat_session_state_contract(snapshot: InterviewChatSessionSnapshot) -> None:
    validate_with_schema(snapshot.model_dump(mode="json"), INTERVIEW_CHAT_SESSION_STATE_SCHEMA_FILENAME)


def _validate_interview_chat_finalize_contract(report: InterviewChatReportResponse) -> None:
    validate_with_schema(report.model_dump(mode="json"), INTERVIEW_CHAT_FINALIZE_SCHEMA_FILENAME)


def _persist_interview_workflow_result(
    result: InterviewWorkflowResponse,
    current_user: dict[str, Any],
    client_ip: str | None,
) -> None:
    user_id = _to_int_or_none(result.user_id) or int(current_user["user_id"])
    role_type = str(current_user.get("role_type") or "system")
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            session_db_id = _persist_interview_session(cur, user_id, result.interview_session)
            report_db_id = _persist_interview_report(cur, user_id, session_db_id, result.diagnosis_report)
            plan_db_id = _persist_learning_plan(cur, user_id, result.diagnosis_report, result.learning_path)
            _insert_interview_workflow_operation_log(
                cur,
                operator_id=user_id,
                operator_type=role_type,
                client_ip=client_ip,
                result=result,
                session_db_id=session_db_id,
                report_db_id=report_db_id,
                plan_db_id=plan_db_id,
            )
        conn.commit()


def _persist_interview_session(cur: Any, user_id: int, interview_session: dict[str, Any] | None) -> int | None:
    if not isinstance(interview_session, dict):
        return None

    question_records = interview_session.get("question_records")
    if not isinstance(question_records, list):
        question_records = []

    current_stage = "completed"
    if question_records and isinstance(question_records[-1], dict):
        phase = question_records[-1].get("phase")
        if phase is not None:
            current_stage = _normalize_optional_text(str(phase)) or "completed"

    interview_mode = _normalize_optional_text(str(interview_session.get("interview_mode") or "")) or "text"
    difficulty = _normalize_optional_text(str(interview_session.get("difficulty") or "")) or "medium"
    start_time = _to_datetime_or_none(interview_session.get("started_at"))
    end_time = _to_datetime_or_none(interview_session.get("ended_at"))
    status = "completed" if end_time else "in_progress"
    total_score = _to_float_or_none(interview_session.get("overall_score"))

    cur.execute(
        """
        INSERT INTO interview_sessions (
            user_id, mode, is_pressure, current_stage, start_time, end_time, status, total_score
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING session_id
        """,
        (user_id, interview_mode, difficulty == "hard", current_stage, start_time, end_time, status, total_score),
    )
    inserted = cur.fetchone()
    if not inserted:
        return None
    session_db_id = int(inserted["session_id"])
    _persist_interview_qa_records(cur, session_db_id, question_records)
    return session_db_id


def _persist_interview_qa_records(cur: Any, session_db_id: int, question_records: list[Any]) -> None:
    for index, record in enumerate(question_records, start=1):
        if not isinstance(record, dict):
            continue
        question_text = _normalize_optional_text(str(record.get("question") or ""))
        if not question_text:
            continue
        answer_text = _normalize_optional_text(str(record.get("answer") or ""))
        feedback_text = _normalize_optional_text(str(record.get("feedback") or ""))
        followup_question = _normalize_optional_text(str(record.get("followup_question") or ""))
        followup_answer = _normalize_optional_text(str(record.get("followup_answer") or ""))
        has_followup = bool(followup_question or followup_answer)
        cur.execute(
            """
            INSERT INTO qa_records (
                session_id,
                question_order,
                question_text,
                answer_text,
                score,
                feedback,
                has_followup,
                followup_question,
                followup_answer
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                session_db_id,
                index,
                question_text,
                answer_text,
                _to_float_or_none(record.get("score")),
                feedback_text,
                has_followup,
                followup_question,
                followup_answer,
            ),
        )


def _persist_interview_report(
    cur: Any,
    user_id: int,
    session_db_id: int | None,
    diagnosis_report: dict[str, Any] | None,
) -> int | None:
    if session_db_id is None or not isinstance(diagnosis_report, dict):
        return None

    dimension_scores = diagnosis_report.get("dimension_scores")
    if not isinstance(dimension_scores, dict):
        dimension_scores = {}

    top_gap_dimensions = diagnosis_report.get("top_gap_dimensions")
    if not isinstance(top_gap_dimensions, list):
        top_gap_dimensions = []

    improvement_suggestions = diagnosis_report.get("improvement_suggestions")
    if not isinstance(improvement_suggestions, list):
        improvement_suggestions = []

    summary = _normalize_optional_text(
        f"智能体诊断报告（report_id={diagnosis_report.get('report_id', '')}）"
    )
    weaknesses = _normalize_optional_text(
        "、".join([str(item).strip() for item in top_gap_dimensions if str(item).strip()][:3])
    )

    cur.execute(
        """
        INSERT INTO interview_reports (
            session_id,
            summary,
            comprehensive_score,
            strengths,
            weaknesses,
            radar_data,
            priority_weakness,
            suggestions,
            generated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s::jsonb, %s, %s)
        ON CONFLICT (session_id) DO UPDATE SET
            summary = EXCLUDED.summary,
            comprehensive_score = EXCLUDED.comprehensive_score,
            strengths = EXCLUDED.strengths,
            weaknesses = EXCLUDED.weaknesses,
            radar_data = EXCLUDED.radar_data,
            priority_weakness = EXCLUDED.priority_weakness,
            suggestions = EXCLUDED.suggestions,
            generated_at = EXCLUDED.generated_at
        RETURNING report_id
        """,
        (
            session_db_id,
            summary,
            _to_float_or_none(diagnosis_report.get("overall_score")),
            _infer_strengths_text(dimension_scores),
            weaknesses,
            json.dumps(dimension_scores, ensure_ascii=False),
            json.dumps(top_gap_dimensions, ensure_ascii=False),
            _render_suggestions_text(improvement_suggestions),
            _to_datetime_or_none(diagnosis_report.get("generated_at")) or datetime.now(timezone.utc),
        ),
    )
    inserted = cur.fetchone()
    report_db_id = int(inserted["report_id"]) if inserted else None

    _persist_interview_improvement_suggestions(cur, user_id, session_db_id, improvement_suggestions)
    _persist_diagnosis_ability_snapshot(cur, user_id, dimension_scores)
    return report_db_id


def _persist_interview_improvement_suggestions(
    cur: Any,
    user_id: int,
    source_session_id: int,
    suggestions: list[Any],
) -> None:
    cur.execute(
        """
        DELETE FROM improvement_suggestions
        WHERE user_id = %s
          AND source_type = 'interview_workflow'
          AND source_id = %s
        """,
        (user_id, source_session_id),
    )

    for suggestion in suggestions:
        if not isinstance(suggestion, dict):
            continue
        dimension = _normalize_optional_text(str(suggestion.get("dimension") or "")) or "unknown"
        title = _normalize_optional_text(str(suggestion.get("title") or "能力提升建议")) or "能力提升建议"
        action_items = suggestion.get("action_items")
        if not isinstance(action_items, list):
            action_items = []
        normalized_actions = [
            _normalize_optional_text(str(item or ""))
            for item in action_items
        ]
        normalized_actions = [item for item in normalized_actions if item]
        if not normalized_actions:
            normalized_actions = [title]

        for action in normalized_actions:
            content = _truncate_text(f"[{dimension}] {title}：{action}", 500)
            cur.execute(
                """
                INSERT INTO improvement_suggestions (
                    user_id, source_type, source_id, content, is_completed
                )
                VALUES (%s, 'interview_workflow', %s, %s, FALSE)
                """,
                (user_id, source_session_id, content),
            )


def _persist_diagnosis_ability_snapshot(cur: Any, user_id: int, dimension_scores: dict[str, Any]) -> None:
    if not dimension_scores:
        return
    cur.execute(
        """
        INSERT INTO ability_radar (
            user_id, skill_score, communication_score, project_score, learning_score, pressure_score, snapshot_time
        )
        VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        """,
        (
            user_id,
            _to_float_or_none(dimension_scores.get("professional_skill")),
            _to_float_or_none(dimension_scores.get("communication")),
            _to_float_or_none(dimension_scores.get("project_experience")),
            _to_float_or_none(dimension_scores.get("learning_ability")),
            _to_float_or_none(dimension_scores.get("pressure_resistance")),
        ),
    )


def _persist_learning_plan(
    cur: Any,
    user_id: int,
    diagnosis_report: dict[str, Any] | None,
    learning_path: dict[str, Any] | None,
) -> int | None:
    if not isinstance(learning_path, dict):
        return None

    week_plans = learning_path.get("weeks")
    if not isinstance(week_plans, list):
        week_plans = []
    estimated_weeks = _to_int_or_none(learning_path.get("total_weeks")) or len(week_plans) or 1

    current_match_score = None
    if isinstance(diagnosis_report, dict):
        current_match_score = _to_float_or_none(diagnosis_report.get("overall_score"))
    expected_match_score = (
        min(100.0, round(current_match_score + 12.0, 2))
        if current_match_score is not None
        else None
    )

    cur.execute(
        """
        INSERT INTO study_plans (
            user_id,
            target_job_id,
            current_match_score,
            expected_match_score,
            estimated_weeks,
            status
        )
        VALUES (%s, %s, %s, %s, %s, 'active')
        RETURNING plan_id
        """,
        (user_id, None, current_match_score, expected_match_score, estimated_weeks),
    )
    inserted = cur.fetchone()
    if not inserted:
        return None
    plan_id = int(inserted["plan_id"])

    for index, week_plan in enumerate(week_plans, start=1):
        if not isinstance(week_plan, dict):
            continue
        week_number = _to_int_or_none(week_plan.get("week")) or index
        tasks = week_plan.get("tasks")
        if not isinstance(tasks, list):
            tasks = []
        for task in tasks:
            if not isinstance(task, dict):
                continue
            task_type = _normalize_optional_text(str(task.get("resource_type") or "")) or "learning_task"
            task_title = _normalize_optional_text(str(task.get("title") or "")) or "学习任务"
            notes = _normalize_optional_text(str(task.get("notes") or ""))
            task_desc = task_title if not notes else f"{task_title}（{notes}）"
            cur.execute(
                """
                INSERT INTO study_plan_tasks (
                    plan_id,
                    week_number,
                    task_type,
                    resource_id,
                    task_desc
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    plan_id,
                    week_number,
                    task_type,
                    _to_int_or_none(task.get("resource_id")),
                    _truncate_text(task_desc, 255),
                ),
            )
    return plan_id


def _insert_interview_workflow_operation_log(
    cur: Any,
    operator_id: int,
    operator_type: str,
    client_ip: str | None,
    result: InterviewWorkflowResponse,
    session_db_id: int | None,
    report_db_id: int | None,
    plan_db_id: int | None,
) -> None:
    observability_payload = result.observability if isinstance(result.observability, dict) else {}
    details = {
        "request_id": result.request_id,
        "status": result.status,
        "target_job_title": result.target_job_title,
        "workflow_payload": result.model_dump(mode="json"),
        "failed_node": observability_payload.get("failed_node"),
        "node_timings_ms": observability_payload.get("node_timings_ms", {}),
        "retry_logs": observability_payload.get("retry_logs", []),
        "persisted_refs": {
            "session_id": session_db_id,
            "report_id": report_db_id,
            "plan_id": plan_db_id,
        },
        "error_count": len(result.errors),
    }
    cur.execute(
        """
        INSERT INTO operation_logs (
            operator_id,
            operator_type,
            action,
            target_type,
            target_id,
            details,
            ip_address,
            created_at
        )
        VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, CURRENT_TIMESTAMP)
        """,
        (
            operator_id,
            operator_type,
            "agent_interview_workflow_invoke",
            "interview_workflow",
            session_db_id,
            json.dumps(details, ensure_ascii=False),
            client_ip,
        ),
    )


def _infer_strengths_text(dimension_scores: dict[str, Any]) -> str | None:
    labels = {
        "professional_skill": "专业能力",
        "project_experience": "项目经验",
        "communication": "表达沟通",
        "learning_ability": "学习能力",
        "pressure_resistance": "抗压能力",
        "career_fit": "岗位契合",
    }
    scored_dimensions: list[tuple[str, float]] = []
    for key, value in dimension_scores.items():
        score = _to_float_or_none(value)
        if score is None:
            continue
        scored_dimensions.append((str(key), score))
    if not scored_dimensions:
        return None
    scored_dimensions.sort(key=lambda item: item[1], reverse=True)
    top_dimensions = scored_dimensions[:2]
    fragments = [f"{labels.get(name, name)}({score:.1f})" for name, score in top_dimensions]
    return f"优势维度：{'、'.join(fragments)}"


def _render_suggestions_text(suggestions: list[Any]) -> str | None:
    lines: list[str] = []
    for suggestion in suggestions:
        if not isinstance(suggestion, dict):
            continue
        dimension = _normalize_optional_text(str(suggestion.get("dimension") or "")) or "unknown"
        title = _normalize_optional_text(str(suggestion.get("title") or "")) or "提升建议"
        action_items = suggestion.get("action_items")
        if not isinstance(action_items, list):
            action_items = []
        normalized_actions = [
            _normalize_optional_text(str(item or ""))
            for item in action_items
        ]
        normalized_actions = [item for item in normalized_actions if item]
        if normalized_actions:
            lines.append(f"[{dimension}] {title}：" + "；".join(normalized_actions))
        else:
            lines.append(f"[{dimension}] {title}")
    return _normalize_optional_text("\n".join(lines))


def _to_datetime_or_none(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    text = _normalize_optional_text(str(value))
    if not text:
        return None
    normalized_text = text.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(normalized_text)
    except ValueError:
        return None


def _to_float_or_none(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_int_or_none(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _truncate_text(value: str, max_length: int) -> str:
    if len(value) <= max_length:
        return value
    return value[: max_length - 1] + "…"


def _require_roles(user: dict[str, Any], allowed_roles: set[str]) -> None:
    role_type = str(user.get("role_type", "")).lower()
    if role_type not in allowed_roles:
        raise HTTPException(status_code=403, detail="你没有权限执行该操作。")


def _resolve_company_for_job_creation(
    cur: Any,
    current_user: dict[str, Any],
    company_id: int | None,
) -> int:
    user_id = int(current_user["user_id"])
    role_type = str(current_user["role_type"])
    username = str(current_user["username"])

    if company_id is not None:
        cur.execute("SELECT company_id FROM companies WHERE company_id = %s LIMIT 1", (company_id,))
        existing_company = cur.fetchone()
        if not existing_company:
            raise HTTPException(status_code=404, detail="企业不存在，请先创建企业信息。")
        return int(existing_company["company_id"])

    if role_type == "admin":
        raise HTTPException(status_code=400, detail="管理员发布岗位时请传入 company_id。")

    cur.execute("SELECT company_id FROM hr_profiles WHERE user_id = %s LIMIT 1", (user_id,))
    profile = cur.fetchone()
    if profile:
        return int(profile["company_id"])

    generated_name = f"{username}企业"
    generated_credit_code = f"AUTO-HR-{user_id}-{int(datetime.now().timestamp())}"
    cur.execute(
        """
        INSERT INTO companies (name, credit_code, auth_status, created_at, updated_at)
        VALUES (%s, %s, 'pending', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        RETURNING company_id
        """,
        (generated_name, generated_credit_code),
    )
    company_row = cur.fetchone()
    if not company_row:
        raise HTTPException(status_code=500, detail="自动创建企业信息失败，请稍后重试。")
    resolved_company_id = int(company_row["company_id"])

    cur.execute(
        """
        INSERT INTO hr_profiles (user_id, company_id, position, auth_status, created_at, updated_at)
        VALUES (%s, %s, %s, 'pending', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        ON CONFLICT (user_id) DO UPDATE SET company_id = EXCLUDED.company_id, updated_at = CURRENT_TIMESTAMP
        """,
        (user_id, resolved_company_id, "HR"),
    )
    return resolved_company_id


def _resolve_resume_id_for_application(cur: Any, user_id: int, resume_id: int | None) -> int:
    if resume_id is not None:
        cur.execute(
            """
            SELECT resume_id
            FROM resumes
            WHERE resume_id = %s
              AND user_id = %s
              AND deleted_at IS NULL
            LIMIT 1
            """,
            (resume_id, user_id),
        )
        existing = cur.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="简历不存在或不属于当前账号。")
        return int(existing["resume_id"])

    cur.execute(
        """
        SELECT resume_id
        FROM resumes
        WHERE user_id = %s
          AND deleted_at IS NULL
        ORDER BY is_default DESC, updated_at DESC
        LIMIT 1
        """,
        (user_id,),
    )
    latest = cur.fetchone()
    if latest:
        return int(latest["resume_id"])

    cur.execute(
        """
        INSERT INTO resumes (user_id, version, file_name, is_default, parsed_data, created_at, updated_at)
        VALUES (%s, 1, %s, TRUE, '{}'::jsonb, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        RETURNING resume_id
        """,
        (user_id, "默认简历"),
    )
    created = cur.fetchone()
    if not created:
        raise HTTPException(status_code=500, detail="自动生成默认简历失败，请稍后重试。")
    return int(created["resume_id"])


def _build_job_item(row: dict[str, Any]) -> JobItem:
    return JobItem(
        job_id=int(row["job_id"]),
        company_id=int(row["company_id"]),
        company_name=row.get("company_name"),
        title=str(row["title"]),
        category=row.get("category"),
        description=row.get("description"),
        requirements=row.get("requirements"),
        salary_type=str(row.get("salary_type") or "month"),
        salary_min=row.get("salary_min"),
        salary_max=row.get("salary_max"),
        city=row.get("city"),
        experience_required=row.get("experience_required"),
        education_required=row.get("education_required"),
        status=str(row["status"]),
        publish_time=_to_iso_datetime(row.get("publish_time")),
        close_time=_to_iso_datetime(row.get("close_time")),
        created_by=int(row["created_by"]) if row.get("created_by") is not None else None,
        created_at=_to_iso_datetime(row.get("created_at")) or "",
        updated_at=_to_iso_datetime(row.get("updated_at")) or "",
        is_favorited=bool(row.get("is_favorited", False)),
    )


def _build_application_item(row: dict[str, Any]) -> ApplicationItem:
    return ApplicationItem(
        application_id=int(row["application_id"]),
        job_id=int(row["job_id"]),
        job_title=str(row["job_title"]),
        company_name=row.get("company_name"),
        resume_id=int(row["resume_id"]),
        status=str(row["status"]),
        match_score=float(row["match_score"]) if row.get("match_score") is not None else None,
        cover_letter=row.get("cover_letter"),
        applied_time=_to_iso_datetime(row.get("applied_time")) or "",
        last_update=_to_iso_datetime(row.get("last_update")) or "",
    )


def _build_application_log_item(row: dict[str, Any]) -> ApplicationStatusLogItem:
    return ApplicationStatusLogItem(
        log_id=int(row["log_id"]),
        from_status=row.get("from_status"),
        to_status=str(row["to_status"]),
        operator_id=int(row["operator_id"]) if row.get("operator_id") is not None else None,
        operator_type=row.get("operator_type"),
        remark=row.get("remark"),
        created_at=_to_iso_datetime(row.get("created_at")) or "",
    )


def _fetch_skill_catalog(cur: Any) -> list[dict[str, Any]]:
    cur.execute("SELECT skill_id, skill_name, category FROM skills ORDER BY skill_id")
    return list(cur.fetchall())


def _ensure_user_exists(cur: Any, user_id: int) -> None:
    cur.execute("SELECT 1 FROM users WHERE user_id = %s LIMIT 1", (user_id,))
    if not cur.fetchone():
        raise HTTPException(status_code=404, detail=f"用户不存在：user_id={user_id}")


def _save_ability_radar_and_skill_masteries(
    cur: Any,
    user_id: int,
    ability_evaluation: AbilityEvaluationResponse,
) -> None:
    _insert_ability_radar(cur, user_id, ability_evaluation)
    _save_skill_masteries(cur, user_id, ability_evaluation)


def _save_ability_evaluation(
    cur: Any,
    user_id: int,
    profile: ResumeProfile,
    ability_evaluation: AbilityEvaluationResponse,
) -> None:
    _insert_ability_radar(cur, user_id, ability_evaluation)
    user_vector_json = json.dumps(
        _build_user_vector_payload(profile, ability_evaluation),
        ensure_ascii=False,
    )
    cur.execute(
        """
        INSERT INTO job_seeker_profiles (user_id, user_vector, created_at, updated_at)
        VALUES (%s, %s::jsonb, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        ON CONFLICT (user_id) DO UPDATE SET
            user_vector = EXCLUDED.user_vector,
            updated_at = CURRENT_TIMESTAMP
        """,
        (user_id, user_vector_json),
    )
    _save_skill_masteries(cur, user_id, ability_evaluation)


def _insert_ability_radar(
    cur: Any,
    user_id: int,
    ability_evaluation: AbilityEvaluationResponse,
) -> None:
    radar_payload = ability_scores_to_radar_payload(ability_evaluation.ability_scores)
    cur.execute(
        """
        INSERT INTO ability_radar (
            user_id, skill_score, communication_score, project_score, learning_score, pressure_score, snapshot_time
        )
        VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        RETURNING snapshot_time
        """,
        (
            user_id,
            radar_payload["skill_score"],
            radar_payload["communication_score"],
            radar_payload["project_score"],
            radar_payload["learning_score"],
            radar_payload["pressure_score"],
        ),
    )
    inserted = cur.fetchone()
    if inserted and inserted.get("snapshot_time"):
        ability_evaluation.snapshot_time = _to_iso_datetime(inserted["snapshot_time"])


def _save_skill_masteries(
    cur: Any,
    user_id: int,
    ability_evaluation: AbilityEvaluationResponse,
) -> None:
    cur.execute("DELETE FROM user_skill_masteries WHERE user_id = %s", (user_id,))
    for item in ability_evaluation.skill_masteries:
        cur.execute(
            """
            INSERT INTO user_skill_masteries (
                user_id, skill_id, skill_name, category, mastery_score, mastery_level, evidence, source,
                created_at, updated_at
            )
            VALUES (
                %s,
                (SELECT skill_id FROM skills WHERE lower(skill_name) = lower(%s) LIMIT 1),
                %s,
                %s,
                %s,
                %s,
                %s::jsonb,
                'resume_profile',
                CURRENT_TIMESTAMP,
                CURRENT_TIMESTAMP
            )
            ON CONFLICT (user_id, skill_name) DO UPDATE SET
                skill_id = EXCLUDED.skill_id,
                category = EXCLUDED.category,
                mastery_score = EXCLUDED.mastery_score,
                mastery_level = EXCLUDED.mastery_level,
                evidence = EXCLUDED.evidence,
                source = EXCLUDED.source,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                user_id,
                item.skill,
                item.skill,
                item.category,
                item.mastery_score,
                item.mastery_level,
                json.dumps(item.evidence, ensure_ascii=False),
            ),
        )


def _build_user_vector_payload(
    profile: ResumeProfile,
    ability_evaluation: AbilityEvaluationResponse,
) -> dict[str, Any]:
    return {
        "skills": profile.skills,
        "target_role": profile.target_role,
        "city": profile.city,
        "ability_scores": ability_evaluation.ability_scores.model_dump(mode="json"),
        "skill_masteries": [
            item.model_dump(mode="json") for item in ability_evaluation.skill_masteries
        ],
        "ability_summary": ability_evaluation.summary,
        "ability_snapshot_time": ability_evaluation.snapshot_time,
    }


def _load_latest_ability_evaluation(cur: Any, user_id: int) -> AbilityEvaluationResponse | None:
    cur.execute(
        """
        SELECT skill_score, communication_score, project_score, learning_score, pressure_score, snapshot_time
        FROM ability_radar
        WHERE user_id = %s
        ORDER BY snapshot_time DESC, radar_id DESC
        LIMIT 1
        """,
        (user_id,),
    )
    radar = cur.fetchone()
    if not radar:
        return None

    cur.execute(
        "SELECT user_vector FROM job_seeker_profiles WHERE user_id = %s LIMIT 1",
        (user_id,),
    )
    profile_row = cur.fetchone()
    user_vector = _json_dict(profile_row.get("user_vector") if profile_row else None)
    skill_masteries = _load_skill_masteries(cur, user_id)
    if not skill_masteries:
        skill_masteries = user_vector.get("skill_masteries", [])

    return AbilityEvaluationResponse(
        user_id=user_id,
        ability_scores=AbilityScores(
            professional_skill=int(float(radar["skill_score"])),
            project_experience=int(float(radar["project_score"])),
            communication=int(float(radar["communication_score"])),
            learning_ability=int(float(radar["learning_score"])),
            pressure_resilience=int(float(radar["pressure_score"])),
        ),
        skill_masteries=skill_masteries,
        summary=str(user_vector.get("ability_summary") or "暂无能力摘要。"),
        snapshot_time=_to_iso_datetime(radar.get("snapshot_time")),
    )


def _load_skill_masteries(cur: Any, user_id: int) -> list[dict[str, Any]]:
    cur.execute(
        """
        SELECT skill_name, category, mastery_score, mastery_level, evidence
        FROM user_skill_masteries
        WHERE user_id = %s
        ORDER BY mastery_score DESC, updated_at DESC
        """,
        (user_id,),
    )
    return [
        {
            "skill": str(row["skill_name"]),
            "category": row.get("category"),
            "mastery_score": int(float(row["mastery_score"])),
            "mastery_level": str(row["mastery_level"]),
            "evidence": _json_list(row.get("evidence")),
        }
        for row in cur.fetchall()
    ]


def _json_dict(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            return {}
        return value if isinstance(value, dict) else {}
    return {}


def _json_list(raw: Any) -> list[Any]:
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            return []
        return value if isinstance(value, list) else []
    return []


def _build_resume_item(row: dict[str, Any]) -> ResumeItem:
    return ResumeItem(
        resume_id=int(row["resume_id"]),
        version=int(row.get("version") or 1),
        file_name=row.get("file_name"),
        file_url=row.get("file_url"),
        is_default=bool(row.get("is_default", False)),
        created_at=_to_iso_datetime(row.get("created_at")) or "",
        updated_at=_to_iso_datetime(row.get("updated_at")) or "",
    )


def _resume_profile_from_json(raw: Any) -> ResumeProfile | None:
    if raw is None:
        return None

    payload: Any = raw
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            return None

    if not isinstance(payload, dict):
        return None

    try:
        return ResumeProfile(**payload)
    except Exception as e:
        import traceback
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to parse ResumeProfile: {e}\n{traceback.format_exc()}")
        return None


def _load_latest_resume_profile(cur: Any, user_id: int) -> ResumeProfile | None:
    cur.execute(
        """
        SELECT r.file_name, r.updated_at,
               rp.name, rp.phone, rp.email, rp.city, rp.target_role, rp.target_salary,
               rp.education as educations, rp.work_experience, rp.skills, rp.projects, rp.raw_text
        FROM resumes r
        LEFT JOIN resume_parsed rp ON r.resume_id = rp.resume_id
        WHERE r.user_id = %s
          AND r.deleted_at IS NULL
        ORDER BY r.is_default DESC, r.updated_at DESC
        LIMIT 1
        """,
        (user_id,),
    )
    row = cur.fetchone()
    if not row:
        return None

    profile = _resume_profile_from_json(dict(row))
    if profile is None:
        return None

    if not profile.source_file_name and row.get("file_name"):
        profile.source_file_name = str(row["file_name"])
    if not profile.updated_at and row.get("updated_at"):
        profile.updated_at = _to_iso_datetime(row.get("updated_at")) or ""
    return profile


def _build_announcement_item(row: dict[str, Any]) -> AnnouncementItem:
    return AnnouncementItem(
        announcement_id=int(row["announcement_id"]),
        title=str(row["title"]),
        content=str(row["content"]),
        publish_time=_to_iso_datetime(row.get("publish_time")),
    )


def _build_notification_item(row: dict[str, Any]) -> NotificationItem:
    return NotificationItem(
        notification_id=int(row["notification_id"]),
        biz_type=row.get("biz_type"),
        biz_id=int(row["biz_id"]) if row.get("biz_id") is not None else None,
        title=str(row["title"]),
        content=str(row["content"]),
        is_read=bool(row.get("is_read", False)),
        read_at=_to_iso_datetime(row.get("read_at")),
        created_at=_to_iso_datetime(row.get("created_at")) or "",
    )


def _build_todo_item(row: dict[str, Any]) -> TodoItem:
    return TodoItem(
        todo_id=int(row["todo_id"]),
        title=str(row["title"]),
        description=row.get("description"),
        status=str(row["status"]),
        priority=row.get("priority"),
        action_url=row.get("action_url"),
        due_at=_to_iso_datetime(row.get("due_at")),
        created_at=_to_iso_datetime(row.get("created_at")) or "",
        updated_at=_to_iso_datetime(row.get("updated_at")) or "",
    )


def _extract_salary_range(target_salary: str | None) -> tuple[int | None, int | None]:
    normalized = _normalize_optional_text(target_salary)
    if not normalized:
        return None, None

    text = normalized.lower().replace(" ", "")
    raw_numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if not raw_numbers:
        return None, None

    has_k_unit = "k" in text
    numbers = [int(float(value) * (1000 if has_k_unit else 1)) for value in raw_numbers]
    if len(numbers) == 1:
        return numbers[0], numbers[0]

    first = numbers[0]
    second = numbers[1]
    return (first, second) if first <= second else (second, first)


def _normalize_job_status(status: str) -> str:
    normalized = status.strip().lower()
    if normalized not in JOB_ALLOWED_STATUSES:
        raise HTTPException(status_code=400, detail=f"不支持的岗位状态：{status}")
    return normalized


def _normalize_application_status(status: str) -> str:
    normalized = status.strip().lower()
    if normalized not in APPLICATION_ALLOWED_STATUSES:
        raise HTTPException(status_code=400, detail=f"不支持的投递状态：{status}")
    return normalized


def _normalize_todo_status(status: str) -> str:
    normalized = status.strip().lower()
    if normalized not in TODO_ALLOWED_STATUSES:
        raise HTTPException(status_code=400, detail=f"不支持的待办状态：{status}")
    return normalized


def _normalize_todo_priority(priority: str) -> str:
    normalized = priority.strip().lower()
    if normalized not in TODO_ALLOWED_PRIORITIES:
        raise HTTPException(status_code=400, detail=f"不支持的待办优先级：{priority}")
    return normalized


def _to_iso_datetime(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.isoformat(timespec="seconds")
    return str(value)

def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _normalize_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None

def _normalize_text_list(values: list[str] | None) -> list[str]:
    if not values:
        return []

    normalized_values: list[str] = []
    seen: set[str] = set()
    for value in values:
        text = str(value).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        normalized_values.append(text)
    return normalized_values


def _normalize_dimension_list(values: list[str] | None) -> list[str]:
    if not values:
        return []

    normalized_dimensions: list[str] = []
    seen: set[str] = set()
    for value in values:
        dimension = str(value).strip().lower()
        if not dimension or dimension not in INTERVIEW_EXP_ALLOWED_DIMENSIONS or dimension in seen:
            continue
        seen.add(dimension)
        normalized_dimensions.append(dimension)
    return normalized_dimensions


def _normalize_dimension_gap_scores(values: dict[str, float] | None) -> dict[str, float] | None:
    if not values:
        return None

    normalized_scores: dict[str, float] = {}
    for key, score in values.items():
        dimension = str(key).strip().lower()
        if dimension not in INTERVIEW_EXP_ALLOWED_DIMENSIONS:
            continue
        try:
            numeric_score = float(score)
        except (TypeError, ValueError):
            continue
        if numeric_score <= 0:
            continue
        normalized_scores[dimension] = numeric_score
    return normalized_scores or None


def _load_jobseeker_recommendation_context(cur: Any, user_id: int) -> dict[str, Any]:
    context: dict[str, Any] = {
        "desired_job_title": None,
        "resume_target_role": None,
        "resume_skills": [],
    }

    cur.execute(
        """
        SELECT desired_job_title, user_vector
        FROM job_seeker_profiles
        WHERE user_id = %s
        LIMIT 1
        """,
        (user_id,),
    )
    profile_row = cur.fetchone()
    if profile_row:
        context["desired_job_title"] = _normalize_optional_text(profile_row.get("desired_job_title"))

        raw_user_vector = profile_row.get("user_vector")
        if isinstance(raw_user_vector, str):
            try:
                raw_user_vector = json.loads(raw_user_vector)
            except json.JSONDecodeError:
                raw_user_vector = None
        if isinstance(raw_user_vector, dict):
            vector_skills = raw_user_vector.get("skills")
            if isinstance(vector_skills, list):
                context["resume_skills"] = _normalize_text_list([str(item) for item in vector_skills if item is not None])

    cur.execute(
        """
        SELECT parsed_data
        FROM resumes
        WHERE user_id = %s
          AND deleted_at IS NULL
        ORDER BY is_default DESC, updated_at DESC
        LIMIT 1
        """,
        (user_id,),
    )
    resume_row = cur.fetchone()
    if not resume_row:
        return context

    parsed_data = resume_row.get("parsed_data")
    if isinstance(parsed_data, str):
        try:
            parsed_data = json.loads(parsed_data)
        except json.JSONDecodeError:
            parsed_data = None
    if not isinstance(parsed_data, dict):
        return context

    context["resume_target_role"] = _normalize_optional_text(str(parsed_data.get("target_role", "")).strip())

    raw_skills = parsed_data.get("skills")
    if isinstance(raw_skills, list):
        context["resume_skills"] = _normalize_text_list([str(item) for item in raw_skills if item is not None])
    elif isinstance(raw_skills, str):
        split_skills = re.split(r"[，,;；/\\s]+", raw_skills)
        context["resume_skills"] = _normalize_text_list(split_skills)

    return context


def _load_interview_exp_pipeline_module() -> Any | None:
    global _INTERVIEW_EXP_PIPELINE_MODULE, _INTERVIEW_EXP_PIPELINE_LOAD_ERROR

    if _INTERVIEW_EXP_PIPELINE_MODULE is not None:
        return _INTERVIEW_EXP_PIPELINE_MODULE
    if _INTERVIEW_EXP_PIPELINE_LOAD_ERROR is not None:
        return None

    if not INTERVIEW_EXP_PIPELINE_PATH.exists():
        _INTERVIEW_EXP_PIPELINE_LOAD_ERROR = f"未找到推荐流水线文件：{INTERVIEW_EXP_PIPELINE_PATH}"
        return None
    if not INTERVIEW_EXP_MOCK_DATA_PATH.exists():
        _INTERVIEW_EXP_PIPELINE_LOAD_ERROR = f"未找到面经样本文件：{INTERVIEW_EXP_MOCK_DATA_PATH}"
        return None

    module_dir = str(INTERVIEW_EXP_PIPELINE_PATH.parent.resolve())
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)

    module_name = "zhihang_interview_exp_pipeline"
    spec = importlib.util.spec_from_file_location(module_name, INTERVIEW_EXP_PIPELINE_PATH)
    if spec is None or spec.loader is None:
        _INTERVIEW_EXP_PIPELINE_LOAD_ERROR = "推荐流水线模块加载失败：无法创建 import 规格。"
        return None

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        _INTERVIEW_EXP_PIPELINE_LOAD_ERROR = str(exc)
        return None

    recommend_fn = getattr(module, "recommend_interview_experiences", None)
    if not callable(recommend_fn):
        _INTERVIEW_EXP_PIPELINE_LOAD_ERROR = "推荐流水线模块缺少 recommend_interview_experiences 可调用函数。"
        return None

    _INTERVIEW_EXP_PIPELINE_MODULE = module
    _INTERVIEW_EXP_PIPELINE_LOAD_ERROR = None
    return _INTERVIEW_EXP_PIPELINE_MODULE

def _load_orchestrator_runner() -> Any | None:
    global _ORCHESTRATOR_RUNNER, _ORCHESTRATOR_LOAD_ERROR

    if _ORCHESTRATOR_RUNNER is not None:
        return _ORCHESTRATOR_RUNNER
    if _ORCHESTRATOR_LOAD_ERROR is not None:
        return None

    try:
        from algorithms.agents.orchestrator.graph import run_orchestrator
    except Exception as exc:
        _ORCHESTRATOR_LOAD_ERROR = str(exc)
        return None

    _ORCHESTRATOR_RUNNER = run_orchestrator
    _ORCHESTRATOR_LOAD_ERROR = None
    return _ORCHESTRATOR_RUNNER


def _build_auth_response(user_info: dict[str, Any]) -> AuthResponse:
    token, expires_in = issue_access_token(
        {
            "uid": int(user_info["user_id"]),
            "username": str(user_info["username"]),
            "role_type": str(user_info["role_type"]),
        }
    )
    user = AuthUser(
        user_id=int(user_info["user_id"]),
        username=str(user_info["username"]),
        phone=str(user_info["phone"]) if user_info.get("phone") else None,
        email=str(user_info["email"]) if user_info.get("email") else None,
        role_type=str(user_info["role_type"]),
    )
    return AuthResponse(access_token=token, expires_in=expires_in, user=user)
# ============================================================
# 相似用户推荐接口（fky） ↓
# ============================================================
@app.post("/api/v1/recommend/similar-users")
def recommend_similar_users(
        request: dict,
        authorization: str | None = Header(default=None),
):
    current_user = _require_current_user(authorization)

    # 优先用前端传的 user_id，没有则从 token 取
    user_id = request.get("user_id") or current_user["user_id"]
    top_k = min(request.get("top_k", 10), 50)
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            target = _sim_user_query_profile(cur, user_id)
            if not target:
                return {
                    "code": 404,
                    "message": "您还没有完善个人画像，请先上传简历或填写画像信息后再来获取推荐",
                    "data": [],
                    "total": 0
                }
            all_profiles = _sim_user_query_all_profiles(cur)
            if not all_profiles:
                return {"code": 200, "message": "success", "data": [], "total": 0}
    similar_users = _similar_users_algo(target, all_profiles, k=top_k)
    return {
        "code": 200,
        "message": "success",
        "data": similar_users,
        "total": len(similar_users),
    }
@app.post("/api/v1/recommend/similar-users/jobs")
def recommend_similar_users_jobs(
        request: dict,
        authorization: str | None = Header(default=None),
):
    current_user = _require_current_user(authorization)
    user_id = request.get("user_id") or current_user["user_id"]
    top_k = min(request.get("top_k", 10), 50)
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            target = _sim_user_query_profile(cur, user_id)
            if not target:
                return {
                    "code": 404,
                    "message": "您还没有完善个人画像，请先上传简历或填写画像信息后再来获取推荐",
                    "data": [],
                    "total": 0
                }
            all_profiles = _sim_user_query_all_profiles(cur)
    similar_users = _similar_users_algo(target, all_profiles, k=top_k)
    if not similar_users:
        return {"code": 200, "message": "success", "data": [], "total": 0}
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            all_behaviors = _sim_user_query_all_behaviors(cur)
            candidate_ids = set()
            similar_ids = {u["user_id"] for u in similar_users}
            for b in all_behaviors:
                if b["user_id"] in similar_ids and b["target_type"] == "job":
                    candidate_ids.add(b["target_id"])
            jobs_info = _sim_user_query_jobs_info(cur, list(candidate_ids))
    recs = _collaborative_algo(
        similar_users=similar_users,
        behaviors=all_behaviors,
        target_user_id=user_id,
        mock_jobs=jobs_info,
        mock_experiences=None,
    )
    result = []
    for job in recs["jobs"][:top_k]:
        result.append({
            "job_id": job["job_id"],
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "heat": job["heat"],
            "reason": f"与您相似的用户中有 {job['heat']} 人关注了该岗位",
        })
    return {"code": 200, "message": "success", "data": result, "total": len(result)}
@app.post("/api/v1/recommend/similar-users/interviews")
def recommend_similar_users_interviews(
        request: dict,
        authorization: str | None = Header(default=None),
):
    current_user = _require_current_user(authorization)
    user_id = request.get("user_id") or current_user["user_id"]
    top_k = min(request.get("top_k", 10), 50)
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            target = _sim_user_query_profile(cur, user_id)
            if not target:
                return {
                    "code": 404,
                    "message": "您还没有完善个人画像，请先上传简历或填写画像信息后再来获取推荐",
                    "data": [],
                    "total": 0
                }
            all_profiles = _sim_user_query_all_profiles(cur)
    similar_users = _similar_users_algo(target, all_profiles, k=top_k)
    if not similar_users:
        return {"code": 200, "message": "success", "data": [], "total": 0}
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            all_behaviors = _sim_user_query_all_behaviors(cur)
            candidate_ids = set()
            similar_ids = {u["user_id"] for u in similar_users}
            for b in all_behaviors:
                if b["user_id"] in similar_ids and b["target_type"] == "exp":
                    candidate_ids.add(b["target_id"])
            exps_info = _sim_user_query_experiences_info(cur, list(candidate_ids))
    recs = _collaborative_algo(
        similar_users=similar_users,
        behaviors=all_behaviors,
        target_user_id=user_id,
        mock_jobs=None,
        mock_experiences=exps_info,
    )
    result = []
    for exp in recs["experiences"][:top_k]:
        result.append({
            "post_id": exp["exp_id"],
            "title": exp.get("title", ""),
            "company": exp.get("company", ""),
            "heat": exp["heat"],
            "reason": f"与您相似的用户中有 {exp['heat']} 人收藏了该面经",
        })
    return {"code": 200, "message": "success", "data": result, "total": len(result)}
# ============================================================
# 相似用户推荐辅助查询函数（适配 api-gateway 的 get_db_connection）
# ============================================================
def _sim_user_query_profile(cur, user_id: int) -> dict | None:
    """查询单个用户画像"""
    cur.execute("""
        SELECT
            jsp.user_id, jsp.real_name, jsp.desired_job_title, jsp.desired_city,
            ar.skill_score, ar.communication_score, ar.project_score,
            ar.learning_score, ar.pressure_score
        FROM job_seeker_profiles jsp
        LEFT JOIN ability_radar ar ON ar.user_id = jsp.user_id
        WHERE jsp.user_id = %s
        ORDER BY ar.snapshot_time DESC
        LIMIT 1
    """, (user_id,))
    row = cur.fetchone()
    if not row:
        return None
    # Python 的 psycopg 返回的是 RealDictRow，可以用 dict() 转
    row = dict(row)
    cur.execute("""
        SELECT skill_name FROM user_skill_masteries
        WHERE user_id = %s AND mastery_score >= 30.0
        ORDER BY mastery_score DESC
    """, (user_id,))
    skills = [r["skill_name"] for r in cur.fetchall()]
    cur.execute("""
        SELECT rp.education
        FROM resume_parsed rp
        JOIN resumes r ON r.resume_id = rp.resume_id
        WHERE r.user_id = %s AND r.deleted_at IS NULL
        ORDER BY r.updated_at DESC
        LIMIT 1
    """, (user_id,))
    edu_row = cur.fetchone()
    education = "本科"
    if edu_row and edu_row.get("education"):
        edu_data = edu_row["education"]
        if isinstance(edu_data, dict):
            education = edu_data.get("degree", "本科")
        elif isinstance(edu_data, list) and edu_data:
            education = edu_data[0].get("degree", "本科")
    return {
        "user_id": row["user_id"],
        "real_name": row["real_name"] or f"用户{user_id}",
        "ability_scores": {
            "skill": float(row["skill_score"] or 0),
            "project": float(row["project_score"] or 0),
            "communication": float(row["communication_score"] or 0),
            "learning": float(row["learning_score"] or 0),
            "pressure": float(row["pressure_score"] or 0),
        },
        "skills": skills,
        "education": education,
        "desired_job": row["desired_job_title"] or "",
        "desired_city": row["desired_city"] or "",
    }
def _sim_user_query_all_profiles(cur) -> list[dict]:
    """查询全量用户画像"""
    cur.execute("""
        SELECT
            jsp.user_id, jsp.real_name, jsp.desired_job_title, jsp.desired_city,
            ar.skill_score, ar.communication_score, ar.project_score,
            ar.learning_score, ar.pressure_score
        FROM job_seeker_profiles jsp
        JOIN ability_radar ar ON ar.user_id = jsp.user_id
    """)
    rows = cur.fetchall()
    if not rows:
        return []
    rows = [dict(r) for r in rows]
    user_ids = [r["user_id"] for r in rows]
    cur.execute("""
        SELECT user_id, skill_name FROM user_skill_masteries
        WHERE user_id = ANY(%s) AND mastery_score >= 30.0
        ORDER BY user_id, mastery_score DESC
    """, (user_ids,))
    skills_map: dict[int, list[str]] = {}
    for sr in cur.fetchall():
        uid = sr["user_id"]
        skills_map.setdefault(uid, []).append(sr["skill_name"])
    cur.execute("""
        SELECT DISTINCT ON (r.user_id) r.user_id, rp.education
        FROM resumes r
        JOIN resume_parsed rp ON rp.resume_id = r.resume_id
        WHERE r.user_id = ANY(%s) AND r.deleted_at IS NULL
        ORDER BY r.user_id, r.updated_at DESC
    """, (user_ids,))
    edu_map: dict[int, str] = {}
    for er in cur.fetchall():
        edu_data = er.get("education")
        degree = "本科"
        if edu_data:
            if isinstance(edu_data, dict):
                degree = edu_data.get("degree", "本科")
            elif isinstance(edu_data, list) and edu_data:
                degree = edu_data[0].get("degree", "本科")
        edu_map[er["user_id"]] = degree
    profiles = []
    for row in rows:
        uid = row["user_id"]
        profiles.append({
            "user_id": uid,
            "real_name": row["real_name"] or f"用户{uid}",
            "ability_scores": {
                "skill": float(row["skill_score"] or 0),
                "project": float(row["project_score"] or 0),
                "communication": float(row["communication_score"] or 0),
                "learning": float(row["learning_score"] or 0),
                "pressure": float(row["pressure_score"] or 0),
            },
            "skills": skills_map.get(uid, []),
            "education": edu_map.get(uid, "本科"),
            "desired_job": row["desired_job_title"] or "",
            "desired_city": row["desired_city"] or "",
        })
    return profiles
def _sim_user_query_all_behaviors(cur) -> list[dict]:
    """查询全量用户行为数据"""
    behaviors = []
    cur.execute("SELECT user_id, job_id FROM applications WHERE deleted_at IS NULL")
    for r in cur.fetchall():
        behaviors.append({"user_id": r["user_id"], "action": "apply", "target_type": "job", "target_id": r["job_id"]})
    cur.execute("SELECT user_id, job_id FROM job_favorites")
    for r in cur.fetchall():
        behaviors.append({"user_id": r["user_id"], "action": "collect", "target_type": "job", "target_id": r["job_id"]})
    cur.execute("SELECT user_id, post_id FROM experience_collections")
    for r in cur.fetchall():
        behaviors.append({"user_id": r["user_id"], "action": "collect", "target_type": "exp", "target_id": r["post_id"]})
    return behaviors
def _sim_user_query_jobs_info(cur, job_ids: list[int]) -> dict[int, dict]:
    """查询岗位基本信息"""
    if not job_ids:
        return {}
    cur.execute("""
        SELECT j.job_id, j.title, c.name AS company_name
        FROM jobs j
        JOIN companies c ON c.company_id = j.company_id
        WHERE j.job_id = ANY(%s)
    """, (job_ids,))
    return {r["job_id"]: {"title": r["title"], "company": r["company_name"]} for r in cur.fetchall()}
def _sim_user_query_experiences_info(cur, post_ids: list[int]) -> dict[int, dict]:
    """查询面经基本信息"""
    if not post_ids:
        return {}
    cur.execute("""
        SELECT post_id, title, company_name, job_category
        FROM interview_experiences
        WHERE post_id = ANY(%s)
    """, (post_ids,))
    return {
        r["post_id"]: {"title": r["title"], "company": r["company_name"] or "", "category": r["job_category"] or ""}
        for r in cur.fetchall()
    }
# ============================================================
# 相似用户推荐接口（fky）↑


# ============================================================
# 数据认领与激活接口（求职者端）
# ============================================================

@app.post("/api/data-claim/find-matching", response_model=DataClaimFindResponse)
def find_matching_external_records(request: DataClaimFindRequest, auth_user: AuthUser = Depends(get_current_user)):
    """根据身份证号查找匹配的外部数据记录"""
    from app.db import get_db_connection
    import logging
    
    logger = logging.getLogger(__name__)
    
    id_card = request.id_card.strip()
    data_source = request.data_source
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                if data_source == "record1":
                    # 查询employment_record_1表
                    cur.execute("""
                        SELECT id, name, idcard_number, phone, employment_company_name, education_degree
                        FROM employment_record_1
                        WHERE idcard_number = %s
                    """, (id_card,))
                else:
                    # 查询employment_record_2表
                    cur.execute("""
                        SELECT id, name, id_card as idcard_number, phone, obt_empt_company as employment_company_name,
                               edu_degree as education_degree
                        FROM employment_record_2
                        WHERE id_card = %s
                    """, (id_card,))
                
                rows = cur.fetchall()
        
        records = []
        for row in rows:
            records.append(ExternalRecordMatchItem(
                id=row["id"],
                name=row.get("name") or "",
                idcard_number=mask_id_card(row.get("idcard_number")),
                phone=row.get("phone"),
                employment_company_name=row.get("employment_company_name"),
                education_degree=convert_education_degree(str(row.get("education_degree") or "")),
                matched_field="身份证号"
            ))
        
        return DataClaimFindResponse(records=records, total=len(records))
    except Exception as e:
        logger.error(f"查找匹配记录失败: {type(e).__name__}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查找匹配记录失败: {str(e)}")


@app.post("/api/data-claim/submit", response_model=DataClaimSubmitResponse)
def submit_data_claim(request: DataClaimSubmitRequest, auth_user: AuthUser = Depends(get_current_user)):
    """提交数据认领申请"""
    from app.db import get_db_connection
    from datetime import datetime
    import logging
    
    logger = logging.getLogger(__name__)
    
    user_id = auth_user.user_id
    data_source = request.data_source
    external_record_id = request.external_record_id
    id_card = request.id_card.strip()
    name = request.name.strip()
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # 检查是否已存在待审核的申请
                cur.execute("""
                    SELECT COUNT(*) as count FROM data_claim_record
                    WHERE user_id = %s AND data_source = %s AND external_record_id = %s AND status = 'pending'
                """, (user_id, data_source, external_record_id))
                
                existing = cur.fetchone()
                if existing and existing["count"] > 0:
                    raise HTTPException(status_code=400, detail="您已提交过该记录的认领申请，正在审核中")
                
                # 插入认领记录
                cur.execute("""
                    INSERT INTO data_claim_record 
                    (user_id, data_source, external_record_id, id_card, name, status, created_at)
                    VALUES (%s, %s, %s, %s, %s, 'pending', %s)
                    RETURNING id
                """, (user_id, data_source, external_record_id, id_card, name, datetime.now().isoformat()))
                
                result = cur.fetchone()
                claim_id = result["id"] if result else None
                conn.commit()
                
                logger.info(f"数据认领申请提交成功: claim_id={claim_id}, user_id={user_id}")
        
        return DataClaimSubmitResponse(
            claim_id=claim_id,
            status="pending",
            message="认领申请已提交，等待审核"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"数据认领申请提交失败: {type(e).__name__}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"提交失败: {str(e)}")


@app.get("/api/data-claim/my-claims", response_model=DataClaimListResponse)
def get_my_claims(
    status: str | None = None,
    auth_user: AuthUser = Depends(get_current_user)
):
    """获取我的认领记录列表"""
    from app.db import get_db_connection
    
    user_id = auth_user.user_id
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            if status:
                cur.execute("""
                    SELECT id, user_id, data_source, external_record_id, id_card, name, 
                           status, reviewed_by, reviewed_at, review_remark, created_at
                    FROM data_claim_record
                    WHERE user_id = %s AND status = %s
                    ORDER BY created_at DESC
                """, (user_id, status))
            else:
                cur.execute("""
                    SELECT id, user_id, data_source, external_record_id, id_card, name, 
                           status, reviewed_by, reviewed_at, review_remark, created_at
                    FROM data_claim_record
                    WHERE user_id = %s
                    ORDER BY created_at DESC
                """, (user_id,))
            
            rows = cur.fetchall()
    
    claims = []
    for row in rows:
        # 将datetime对象转换为ISO格式字符串
        created_at = row["created_at"].isoformat() if row["created_at"] else None
        reviewed_at = row["reviewed_at"].isoformat() if row["reviewed_at"] else None
        
        claims.append(DataClaimRecord(
            id=row["id"],
            user_id=row["user_id"],
            data_source=row["data_source"],
            external_record_id=row["external_record_id"],
            id_card=row["id_card"],
            name=row["name"],
            status=row["status"],
            reviewed_by=row.get("reviewed_by"),
            reviewed_at=reviewed_at,
            review_remark=row.get("review_remark"),
            created_at=created_at
        ))
    
    return DataClaimListResponse(claims=claims, total=len(claims))


@app.delete("/api/data-claim/claims/{claim_id}")
def cancel_claim(claim_id: int, auth_user: AuthUser = Depends(get_current_user)):
    """取消认领申请"""
    from app.db import get_db_connection
    
    user_id = auth_user.user_id
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            # 检查认领记录是否存在且属于当前用户
            cur.execute("""
                SELECT status FROM data_claim_record
                WHERE id = %s AND user_id = %s
            """, (claim_id, user_id))
            
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="认领记录不存在或无权操作")
            
            if row["status"] != "pending":
                raise HTTPException(status_code=400, detail="只能取消待审核状态的申请")
            
            # 更新状态为cancelled
            cur.execute("""
                UPDATE data_claim_record SET status = 'cancelled'
                WHERE id = %s
            """, (claim_id,))
            conn.commit()
    
    return {"message": "认领申请已取消"}


@app.post("/api/data-claim/claims/{claim_id}/activate")
def activate_claimed_data(claim_id: int, auth_user: AuthUser = Depends(get_current_user)):
    """激活已认领的数据（将外部数据关联到用户账户）"""
    from app.db import get_db_connection
    
    user_id = auth_user.user_id
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            # 检查认领记录是否存在、属于当前用户且已审核通过
            cur.execute("""
                SELECT data_source, external_record_id, status
                FROM data_claim_record
                WHERE id = %s AND user_id = %s
            """, (claim_id, user_id))
            
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="认领记录不存在或无权操作")
            
            if row["status"] != "approved":
                raise HTTPException(status_code=400, detail="只能激活已审核通过的认领记录")
            
            data_source = row["data_source"]
            external_record_id = row["external_record_id"]
            
            # 将外部数据记录关联到用户
            if data_source == "record1":
                cur.execute("""
                    UPDATE employment_record_1 SET user_id = %s
                    WHERE id = %s AND user_id IS NULL
                """, (user_id, external_record_id))
            elif data_source == "record2":
                cur.execute("""
                    UPDATE employment_record_2 SET user_id = %s
                    WHERE id = %s AND user_id IS NULL
                """, (user_id, external_record_id))
            
            conn.commit()
    
    return {"message": "数据已成功关联到您的账户"}


# ============================================================
# 数据认领管理接口（管理员端）
# ============================================================

@app.post("/api/admin/data-claim/claims/{claim_id}/review")
def review_data_claim(
    claim_id: int,
    request: DataClaimReviewRequest,
    auth_user: AuthUser = Depends(get_current_admin_user)
):
    """审核认领申请（管理员）"""
    from app.db import get_db_connection
    from datetime import datetime
    
    admin_id = auth_user.user_id
    approved = request.approved
    remark = request.remark
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            # 检查认领记录是否存在且为待审核状态
            cur.execute("""
                SELECT user_id, data_source, external_record_id, status
                FROM data_claim_record
                WHERE id = %s AND status = 'pending'
            """, (claim_id,))
            
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="认领记录不存在或已被处理")
            
            # 更新审核状态
            cur.execute("""
                UPDATE data_claim_record
                SET status = %s, reviewed_by = %s, reviewed_at = %s, review_remark = %s
                WHERE id = %s
            """, ("approved" if approved else "rejected", admin_id, datetime.now().isoformat(), remark, claim_id))
            
            # 如果审核通过，自动激活数据
            if approved:
                user_id = row["user_id"]
                data_source = row["data_source"]
                external_record_id = row["external_record_id"]
                
                if data_source == "record1":
                    cur.execute("""
                        UPDATE employment_record_1 SET user_id = %s
                        WHERE id = %s AND user_id IS NULL
                    """, (user_id, external_record_id))
                elif data_source == "record2":
                    cur.execute("""
                        UPDATE employment_record_2 SET user_id = %s
                        WHERE id = %s AND user_id IS NULL
                    """, (user_id, external_record_id))
            
            conn.commit()
    
    return {"message": "审核完成"}


@app.get("/api/admin/data-claim/pending-claims", response_model=DataClaimListResponse)
def get_pending_claims(auth_user: AuthUser = Depends(get_current_admin_user)):
    """获取所有待审核的认领申请（管理员）"""
    from app.db import get_db_connection
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, user_id, data_source, external_record_id, id_card, name, 
                       status, reviewed_by, reviewed_at, review_remark, created_at
                FROM data_claim_record
                WHERE status = 'pending'
                ORDER BY created_at DESC
            """)
            
            rows = cur.fetchall()
    
    claims = []
    for row in rows:
        # 将datetime对象转换为ISO格式字符串
        created_at = row["created_at"].isoformat() if row["created_at"] else None
        reviewed_at = row["reviewed_at"].isoformat() if row["reviewed_at"] else None
        
        claims.append(DataClaimRecord(
            id=row["id"],
            user_id=row["user_id"],
            data_source=row["data_source"],
            external_record_id=row["external_record_id"],
            id_card=row["id_card"],
            name=row["name"],
            status=row["status"],
            reviewed_by=row.get("reviewed_by"),
            reviewed_at=reviewed_at,
            review_remark=row.get("review_remark"),
            created_at=created_at
        ))
    
    return DataClaimListResponse(claims=claims, total=len(claims))


# ============================================================
# HR端：外部人才库检索功能
# ============================================================

@app.post("/api/hr/talent/search", response_model=TalentSearchResponse)
def search_external_talent(request: TalentSearchRequest, auth_user: AuthUser = Depends(get_current_hr_user)):
    """搜索外部人才库（支持多条件筛选）"""
    from app.db import get_db_connection
    
    keyword = request.keyword.strip() if request.keyword else None
    name = request.name.strip() if request.name else None
    education = request.education.strip() if request.education else None
    skill = request.skill.strip() if request.skill else None
    employment_status = request.employment_status or "all"
    data_source = request.data_source or "both"
    page = request.page
    page_size = request.page_size
    offset = (page - 1) * page_size
    
    results = []
    total = 0
    
    # 构建查询条件（record1）
    where_conditions = []
    params = []
    
    if keyword:
        like_keyword = f"%{keyword}%"
        # record1没有skills字段，只搜索name和company
        where_conditions.append("(name ILIKE %s OR employment_company_name ILIKE %s)")
        params.extend([like_keyword, like_keyword])
    
    if name:
        where_conditions.append("name ILIKE %s")
        params.append(f"%{name}%")
    
    if education:
        where_conditions.append("education_degree ILIKE %s")
        params.append(f"%{education}%")
    
    # record1没有skills字段，跳过skill搜索
    
    if employment_status == "employed":
        where_conditions.append("employed_flag = '1'")
    elif employment_status == "unemployed":
        where_conditions.append("employed_flag = '2'")
    
    # 搜索record1
    if data_source in ["record1", "both"]:
        sql_record1 = """
            SELECT id, name, idcard_number, phone, education_degree, 
                   employment_company_name, employment_address, employed_flag, labour_force_flag,
                   'record1' as data_source
            FROM employment_record_1
        """
        if where_conditions:
            sql_record1 += " WHERE " + " AND ".join(where_conditions)
        
        sql_record1 += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
        params_record1 = params + [page_size, offset]
        
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                count_sql_record1 = "SELECT COUNT(*) as count FROM employment_record_1"
                if where_conditions:
                    count_sql_record1 += " WHERE " + " AND ".join(where_conditions)
                cur.execute(count_sql_record1, params)
                total += int(cur.fetchone()["count"] or 0)

                cur.execute(sql_record1, params_record1)
                rows = cur.fetchall()
                
                for row in rows:
                    results.append(TalentItem(
                        id=row["id"],
                        data_source="record1",
                        name=row.get("name") or "",
                        id_card_masked=mask_id_card(row.get("idcard_number")),
                        phone=row.get("phone"),
                        education=convert_education_degree(str(row.get("education_degree") or "")),
                        skills=None,  # record1没有skills字段
                        company=row.get("employment_company_name"),
                        employment_status=record1_employment_status(row.get("employed_flag")),
                        age=None,  # record1没有age字段
                        gender=None,  # record1没有gender字段
                        location=row.get("employment_address")
                    ))
    
    # 搜索record2（如果选择record2或both）
    if data_source in ["record2", "both"]:
        where_conditions_record2 = []
        params_record2 = []
        
        if keyword:
            like_keyword = f"%{keyword}%"
            # record2使用special_skill字段
            where_conditions_record2.append("(name ILIKE %s OR special_skill ILIKE %s OR obt_empt_company ILIKE %s)")
            params_record2.extend([like_keyword, like_keyword, like_keyword])
        
        if name:
            where_conditions_record2.append("name ILIKE %s")
            params_record2.append(f"%{name}%")
        
        if education:
            where_conditions_record2.append("edu_degree ILIKE %s")
            params_record2.append(f"%{education}%")
        
        if skill:
            # record2使用special_skill字段
            where_conditions_record2.append("special_skill ILIKE %s")
            params_record2.append(f"%{skill}%")
        
        # record2使用obt_empt_status字段表示就业状态（1=已就业，其他=未就业）
        if employment_status == "employed":
            where_conditions_record2.append("obt_empt_status = 1")
        elif employment_status == "unemployed":
            where_conditions_record2.append("obt_empt_status != 1")
        params_record2_filter = list(params_record2)
        
        sql_record2 = """
            SELECT id, name, id_card, phone, edu_degree as education_degree, special_skill as skills, 
                   obt_empt_company as employment_company_name, obt_empt_status, 
                   gender, 'record2' as data_source
            FROM employment_record_2
        """
        if where_conditions_record2:
            sql_record2 += " WHERE " + " AND ".join(where_conditions_record2)
        
        sql_record2 += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
        params_record2 = params_record2 + [page_size, offset]
        
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                count_sql_record2 = "SELECT COUNT(*) as count FROM employment_record_2"
                if where_conditions_record2:
                    count_sql_record2 += " WHERE " + " AND ".join(where_conditions_record2)
                cur.execute(count_sql_record2, params_record2_filter)
                total += int(cur.fetchone()["count"] or 0)

                cur.execute(sql_record2, params_record2)
                rows = cur.fetchall()
                
                for row in rows:
                    results.append(TalentItem(
                        id=row["id"],
                        data_source="record2",
                        name=row.get("name") or "",
                        id_card_masked=mask_id_card(row.get("id_card")),
                        phone=row.get("phone"),
                        education=row.get("education_degree"),
                        skills=row.get("skills"),  # special_skill已别名为skills
                        company=row.get("employment_company_name"),
                        employment_status=record2_employment_status(row.get("obt_empt_status")),
                        age=None,  # record2没有age字段
                        gender=gender_label(row.get("gender")),
                        location=None  # record2没有location字段
                    ))
    
    return TalentSearchResponse(talents=results, total=total, page=page, page_size=page_size)


# ============================================================
@app.get("/api/hr/talent/statistics", response_model=TalentStatisticsResponse)
def get_talent_statistics(auth_user: AuthUser = Depends(get_current_hr_user)):
    """获取人才库统计信息"""
    from app.db import get_db_connection
    import logging
    
    logger = logging.getLogger(__name__)
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # 总人数统计（合并record1和record2）
                cur.execute("SELECT COUNT(*) FROM employment_record_1")
                count1 = cur.fetchone()["count"]
                
                cur.execute("SELECT COUNT(*) FROM employment_record_2")
                count2 = cur.fetchone()["count"]
                
                # 就业状态统计（record1）
                cur.execute("""
                    SELECT 
                        COALESCE(SUM(CASE WHEN employed_flag = '1' THEN 1 ELSE 0 END), 0) as employed,
                        COALESCE(SUM(CASE WHEN employed_flag = '2' THEN 1 ELSE 0 END), 0) as unemployed
                    FROM employment_record_1
                    WHERE labour_force_flag = '1'
                """)
                row1 = cur.fetchone()

                cur.execute("""
                    SELECT
                        COALESCE(SUM(CASE WHEN obt_empt_status = 1 THEN 1 ELSE 0 END), 0) as employed,
                        COALESCE(SUM(CASE WHEN obt_empt_status IS DISTINCT FROM 1 THEN 1 ELSE 0 END), 0) as unemployed
                    FROM employment_record_2
                    WHERE labour_is = 1 OR labour_is IS NULL OR labour_is = -1
                """)
                row2 = cur.fetchone()
                
                # 学历分布（合并record1和record2）
                cur.execute("""
                    SELECT education_degree as degree, COUNT(*) as count
                    FROM employment_record_1
                    WHERE education_degree IS NOT NULL AND education_degree != ''
                    GROUP BY education_degree
                    UNION ALL
                    SELECT edu_degree as degree, COUNT(*) as count
                    FROM employment_record_2
                    WHERE edu_degree IS NOT NULL AND edu_degree != ''
                    GROUP BY edu_degree
                """)
                education_rows = cur.fetchall()
                
                # 热门技能TOP10（从record2的special_skill字段）
                cur.execute("""
                    SELECT UNNEST(STRING_TO_ARRAY(special_skill, ',')) as skill, COUNT(*) as count
                    FROM employment_record_2
                    WHERE special_skill IS NOT NULL AND special_skill != ''
                    GROUP BY skill
                    ORDER BY count DESC
                    LIMIT 10
                """)
                skill_rows = cur.fetchall()
        
        # 构建响应数据
        total_count = (int(count1) if count1 else 0) + (int(count2) if count2 else 0)
        employed_count = (int(row1["employed"]) if row1 and row1["employed"] else 0) + (
            int(row2["employed"]) if row2 and row2["employed"] else 0
        )
        unemployed_count = (int(row1["unemployed"]) if row1 and row1["unemployed"] else 0) + (
            int(row2["unemployed"]) if row2 and row2["unemployed"] else 0
        )
        
        # 合并学历分布（转换为中文名称并归一化）
        education_distribution = {}
        for row in education_rows:
            degree_code = row["degree"] or ""
            # 第一步：将代码转换为中文名称
            degree_name = convert_education_degree(degree_code)
            # 第二步：归一化相似学历（如"初中毕业"、"初中肄业" → "初中"）
            normalized_name = normalize_education_name(degree_name)
            education_distribution[normalized_name] = education_distribution.get(normalized_name, 0) + int(row["count"])
        
        top_skills = []
        for row in skill_rows:
            skill = row["skill"].strip()
            if skill:
                top_skills.append(TopSkillItem(skill=skill, count=int(row["count"])))
        
        # 返回正确的响应对象
        return TalentStatisticsResponse(
            total_count=total_count,
            employed_count=employed_count,
            unemployed_count=unemployed_count,
            education_distribution=education_distribution,
            top_skills=top_skills
        )
    except Exception as e:
        logger.error(f"获取人才统计信息失败: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@app.get("/api/hr/talent/{record_id}", response_model=TalentDetailResponse)
def get_talent_detail(record_id: int, data_source: str = Query("record1", description="数据源类型"), auth_user: AuthUser = Depends(get_current_hr_user)):
    """获取人才详情"""
    from app.db import get_db_connection
    
    if data_source not in ["record1", "record2"]:
        raise HTTPException(status_code=400, detail="无效的数据源类型")
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            if data_source == "record1":
                cur.execute("""
                    SELECT id, name, idcard_number, phone, education_degree,
                           NULL::text as skills,
                           employment_company_name, employed_flag, labour_force_flag,
                           NULL::text as gender,
                           employment_address as location,
                           NULL::text as email,
                           NULL::text as major,
                           NULL::text as work_experience,
                           employment_way as position,
                           NULL::text as salary,
                           created_at, updated_at
                    FROM employment_record_1
                    WHERE id = %s
                """, (record_id,))
            else:
                cur.execute("""
                    SELECT id, name, id_card, phone, edu_degree as education_degree,
                           special_skill as skills,
                           obt_empt_company as employment_company_name,
                           obt_empt_status as employed_flag,
                           labour_is as labour_force_flag,
                           gender,
                           NULL::text as location,
                           NULL::text as email,
                           edu_subject as major,
                           obt_empt_service as work_experience,
                           insitutions as position,
                           desire_salary::text as salary,
                           created_at, updated_at
                    FROM employment_record_2
                    WHERE id = %s
                """, (record_id,))
            
            row = cur.fetchone()
    
    if not row:
        raise HTTPException(status_code=404, detail="人才记录不存在")
    
    idcard_field = "idcard_number" if data_source == "record1" else "id_card"
    employment_status = (
        record1_employment_status(row.get("employed_flag"))
        if data_source == "record1"
        else record2_employment_status(row.get("employed_flag"))
    )
    
    return TalentDetailResponse(
        id=row["id"],
        data_source=data_source,
        name=row.get("name") or "",
        id_card_masked=mask_id_card(row.get(idcard_field)),
        phone=row.get("phone"),
        email=row.get("email"),
        gender=gender_label(row.get("gender")) if data_source == "record2" else row.get("gender"),
        age=None,  # age字段暂时不可用，设为None
        location=row.get("location"),
        education=convert_education_degree(str(row.get("education_degree") or "")),
        major=row.get("major"),
        skills=row.get("skills"),
        work_experience=row.get("work_experience"),
        company=row.get("employment_company_name"),
        position=row.get("position"),
        salary=row.get("salary"),
        employment_status=employment_status,
        labour_force_flag=str(row.get("labour_force_flag")) if row.get("labour_force_flag") is not None else None,
        created_at=str(row.get("created_at")) if row.get("created_at") else None,
        updated_at=str(row.get("updated_at")) if row.get("updated_at") else None
    )
# ============================================================
