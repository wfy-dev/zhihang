from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Any
from app.core.database import execute_query, execute_one, execute_update
import json

router = APIRouter()

# --- Pydantic 结构定义 ---
class ResumeUpdateDTO(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    target_role: Optional[str] = None
    education: Optional[Any] = None
    work_experience: Optional[Any] = None
    skills: Optional[Any] = None
    projects: Optional[Any] = None

# 1. 获取当前登录用户的简历列表
@router.get("/list")
async def get_resume_list(user_id: int):
    query = """
        SELECT r.resume_id, r.file_name, r.is_default, r.created_at, rp.name as candidate_name, rp.target_role
        FROM resumes r
        LEFT JOIN resume_parsed rp ON r.resume_id = rp.resume_id
        WHERE r.user_id = %s AND r.deleted_at IS NULL
        ORDER BY r.is_default DESC, r.created_at DESC
    """
    records = execute_query(query, (user_id,))
    return records

# 2. 获取单份简历的解析详情
@router.get("/detail/{resume_id}")
async def get_resume_detail(resume_id: int):
    query = """
        SELECT rp.resume_id, rp.name, rp.phone, rp.email, rp.city, rp.target_role,
               rp.education, rp.work_experience, rp.skills, rp.projects
        FROM resume_parsed rp
        JOIN resumes r ON rp.resume_id = r.resume_id
        WHERE rp.resume_id = %s AND r.deleted_at IS NULL
    """
    record = execute_one(query, (resume_id,))
    if not record:
        raise HTTPException(status_code=404, detail="未找到该简历详情")
    return record

# 3. 在线保存与更新修改后的简历内容
@router.put("/detail/{resume_id}")
async def update_resume_detail(resume_id: int, data: ResumeUpdateDTO):
    # PostgreSQL 的 jsonb 字段可以直接接收 dict/list，但通过 http 传输时最好序列化为字符串
    
    update_fields = []
    params = []

    # 动态构建 SET 子句
    if data.name is not None:
        update_fields.append("name = %s")
        params.append(data.name)
    if data.phone is not None:
        update_fields.append("phone = %s")
        params.append(data.phone)
    if data.email is not None:
        update_fields.append("email = %s")
        params.append(data.email)
    if data.city is not None:
        update_fields.append("city = %s")
        params.append(data.city)
    if data.target_role is not None:
        update_fields.append("target_role = %s")
        params.append(data.target_role)
    if data.education is not None:
        update_fields.append("education = %s")
        params.append(json.dumps(data.education))
    if data.work_experience is not None:
        update_fields.append("work_experience = %s")
        params.append(json.dumps(data.work_experience))
    if data.skills is not None:
        update_fields.append("skills = %s")
        params.append(json.dumps(data.skills))
    if data.projects is not None:
        update_fields.append("projects = %s")
        params.append(json.dumps(data.projects))

    if not update_fields:
        return {"status": "no-op", "message": "没有提供任何需要更新的字段"}

    query = f"""
        UPDATE resume_parsed
        SET {', '.join(update_fields)},
            updated_at = CURRENT_TIMESTAMP
        WHERE resume_id = %s
    """
    params.append(resume_id)
    
    execute_update(query, tuple(params))

    # Sync to Job Seeker side's parsed_data without cumbersome mapping
    record = execute_one("SELECT parsed_data FROM resumes WHERE resume_id = %s", (resume_id,))
    parsed_data = json.loads(record["parsed_data"]) if record and record["parsed_data"] else {}
    if data.name is not None: parsed_data["name"] = data.name
    if data.phone is not None: parsed_data["phone"] = data.phone
    if data.email is not None: parsed_data["email"] = data.email
    if data.city is not None: parsed_data["city"] = data.city
    if data.target_role is not None: parsed_data["target_role"] = data.target_role
    if data.education is not None: parsed_data["educations"] = data.education
    if data.work_experience is not None: parsed_data["work_experience"] = data.work_experience
    if data.skills is not None: parsed_data["skills"] = data.skills
    if data.projects is not None: parsed_data["projects"] = data.projects

    execute_update(
        "UPDATE resumes SET parsed_data = %s::jsonb WHERE resume_id = %s",
        (json.dumps(parsed_data, ensure_ascii=False), resume_id)
    )

    return {"status": "success", "message": "简历详情已成功同步更新"}

# 4. 设置默认简历（采用事务：先将全部简历设为 false，再将指定简历设为 true）
@router.post("/set-default/{resume_id}")
async def set_default_resume(resume_id: int, user_id: int):
    try:
        # 重置当前用户的所有简历为非默认状态
        reset_query = "UPDATE resumes SET is_default = false WHERE user_id = %s"
        execute_update(reset_query, (user_id,))
        
        # 激活选中的简历为默认简历
        set_query = "UPDATE resumes SET is_default = true WHERE resume_id = %s AND user_id = %s"
        execute_update(set_query, (resume_id, user_id))
        return {"status": "success", "message": "默认简历锁定成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"设置默认简历失败: {str(e)}")
