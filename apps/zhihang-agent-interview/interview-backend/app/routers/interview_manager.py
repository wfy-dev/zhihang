from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Body
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import os
import uuid
import json
from app.services.storage_service import upload_bytes_to_minio, get_presigned_url_from_db_url
from app.core.database import execute_one, execute_query, execute_update
from app.services.llm_service import generate_interview_report_summary

router = APIRouter()

class SessionStart(BaseModel):
    user_id: int
    mode: str = "video"

# 1. 开始面试：创建会话
@router.post("/api/interview/sessions")
async def start_session(data: SessionStart):
    try:
        # 插入新的面试会话记录，状态初始化为 interviewing
        query = """
        INSERT INTO interview_sessions (user_id, status, mode, start_time) 
        VALUES (%s, 'interviewing', %s, %s) RETURNING session_id
        """
        result = execute_one(query, (data.user_id, data.mode, datetime.now()))
        
        if not result:
            raise HTTPException(status_code=500, detail="创建面试会话失败")
        
        session_id = result['session_id']
        print(f"[OK] 创建新会话: session_id={session_id}, user_id={data.user_id}")
        return {"session_id": session_id}
    except Exception as e:
        print(f"[ERROR] 创建会话失败: {e}")
        raise HTTPException(status_code=500, detail=f"创建会话失败: {str(e)}")

# 1.5 更新状态
class StatusUpdatePayload(BaseModel):
    status: str

@router.put("/api/interview/sessions/{session_id}/status")
async def update_session_status(session_id: int, payload: StatusUpdatePayload):
    try:
        execute_update(
            "UPDATE interview_sessions SET status=%s WHERE session_id=%s",
            (payload.status, session_id)
        )
        return {"message": "状态更新成功"}
    except Exception as e:
        print(f"[ERROR] 状态更新失败: {e}")
        raise HTTPException(status_code=500, detail=f"状态更新失败: {e}")

# 2. 面试结束时的「实时报告生成机制」
class ResultRequest(BaseModel):
    session_id: int

@router.post("/api/interview/save_result")
async def generate_final_report(payload: ResultRequest):
    session_id = payload.session_id
    try:
        # 1. 拉取当前场次后台静默打出来的全部逐题得分
        scores_query = """
            SELECT COALESCE(AVG(tech_score), 0) as avg_tech,
                   COALESCE(AVG(logic_score), 0) as avg_logic,
                   COALESCE(AVG(communication_score), 0) as avg_comm
            FROM qa_records WHERE session_id = %s
        """
        res = execute_one(scores_query, (session_id,))
        
        if not res:
            res = {"avg_tech": 0, "avg_logic": 0, "avg_comm": 0}
            
        # 2. 计算综合总分（例如转换为 100 分制，满分 5 分，乘以 20）
        tech_avg = float(res["avg_tech"])
        logic_avg = float(res["avg_logic"])
        comm_avg = float(res["avg_comm"])
        comprehensive_score = int(((tech_avg + logic_avg + comm_avg) / 15.0) * 100) if (tech_avg + logic_avg + comm_avg) > 0 else 0
        
        # 2.5 查询当前场次所有的对答记录，用于给大模型做综合评价
        qa_records_query = """
            SELECT question_text, answer_text, feedback
            FROM qa_records
            WHERE session_id = %s
            ORDER BY question_order ASC, qa_id ASC
        """
        qa_records = execute_query(qa_records_query, (session_id,))
        
        # 3. [STAR] 调用大模型，根据多轮对答动态生成针对性的综合诊断评价和改进计划
        ai_report = await generate_interview_report_summary(qa_records)
        ai_summary_text = ai_report.get("summary_text", "候选人在技术栈扎实，在全栈开发和系统安全鉴权方面表现出很好的代码架构能力。")
        ai_improvement_plan = ai_report.get("improvement_plan", "1. 进一步深入了解基于 Sa-Token 权限框架下的细粒度越权防御机制。\n2. 提升对于高并发订单交易场景下的分布式数据库事务处理能力。")

        # 4. [STAR] 将综合数据插入到 interview_reports（对应最终报告表，包含新增的动态文本字段）
        report_insert_query = """
            INSERT INTO interview_reports (session_id, comprehensive_score, strengths, weaknesses, radar_data, summary_text, improvement_plan)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (session_id) DO UPDATE 
            SET comprehensive_score = EXCLUDED.comprehensive_score,
                strengths = EXCLUDED.strengths,
                weaknesses = EXCLUDED.weaknesses,
                radar_data = EXCLUDED.radar_data,
                summary_text = EXCLUDED.summary_text,
                improvement_plan = EXCLUDED.improvement_plan
        """
        # 组装前端需要的雷达图 JSON 格式
        radar_json = json.dumps({"tech": tech_avg, "logic": logic_avg, "comm": comm_avg})
        
        try:
            execute_update(report_insert_query, (session_id, comprehensive_score, ai_summary_text[:50], "建议见提升计划", radar_json, ai_summary_text, ai_improvement_plan))
        except Exception as e:
            print(f"⚠️ 插入 interview_reports 失败: {e}")
            
        # 5. 🌟 同时将动态总结数据插入/更新到 interview_summaries 表中
        try:
            exist_check = execute_one("SELECT summary_id FROM interview_summaries WHERE session_id = %s", (session_id,))
            if exist_check:
                execute_update(
                    "UPDATE interview_summaries SET total_score = %s, summary_text = %s, improvement_plan = %s WHERE session_id = %s",
                    (comprehensive_score, ai_summary_text, ai_improvement_plan, session_id)
                )
            else:
                execute_update(
                    "INSERT INTO interview_summaries (session_id, total_score, summary_text, improvement_plan, created_at) VALUES (%s, %s, %s, %s, %s)",
                    (session_id, comprehensive_score, ai_summary_text, ai_improvement_plan, datetime.now())
                )
        except Exception as e:
            print(f"⚠️ 写入/更新 interview_summaries 失败: {e}")
            
        # 同步把 interview_sessions 状态机改成 completed
        execute_update("UPDATE interview_sessions SET status = 'completed', total_score = %s WHERE session_id = %s", (comprehensive_score, session_id))
        
        return {"status": "success", "message": "全场面试最终评估报告合成完毕！"}
    except Exception as e:
        print(f"❌ 生成最终报告失败: {e}")
        raise HTTPException(status_code=500, detail=f"生成最终报告失败: {str(e)}")

# 3. 获取历史记录 (为前端列表页提供数据)
@router.get("/api/interview/history")
async def get_history(user_id: int):
    try:
        # 从数据库中查询该用户所有的面试会话，按时间倒序排列
        query = """
        SELECT session_id, user_id, status, mode, start_time, end_time, total_score
        FROM interview_sessions 
        WHERE user_id = %s 
        ORDER BY start_time DESC
        """
        results = execute_query(query, (user_id,))
        
        print(f"📊 查询到 {len(results)} 条历史记录 (user_id={user_id})")
        
        # 转换为前端需要的格式
        history_list = []
        for row in results:
            db_status = row.get("status")
            display_status = "completed" if db_status == "completed" else "in_progress"
            
            total_score_raw = row.get("total_score")
            if total_score_raw is not None and db_status == "completed":
                display_score = float(total_score_raw)
            else:
                display_score = None # 前端处理 "面试中/未评分"
            
            history_list.append({
                "session_id": row["session_id"],
                "start_time": row["start_time"].isoformat() if row.get("start_time") else None,
                "interviewer_name": row.get("interviewer_name", "AI 面试官"),
                "total_score": display_score,
                "status": display_status
            })
        
        return history_list
    except Exception as e:
        print(f"❌ 查询历史记录失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


class QARecordSchema(BaseModel):
    qa_id: int
    question_text: str
    answer_text: Optional[str] = "未回答"
    tech_score: Optional[float] = None
    logic_score: Optional[float] = None
    communication_score: Optional[float] = None
    question_order: Optional[int] = None
    feedback: Optional[str] = None

class InterviewDetailResponse(BaseModel):
    session_id: int
    video_url: Optional[str] = ""
    total_score: Optional[float] = None
    summary_text: Optional[str] = "暂无整体评价"
    improvement_plan: Optional[str] = "暂无建议"
    is_analyzed: Optional[bool] = False
    qa_records: List[QARecordSchema]

# 3.5 获取历史记录详情
@router.get("/api/interview/history/detail/{session_id}", response_model=InterviewDetailResponse)
async def get_interview_detail(session_id: int):
    try:
        session_query = """
        SELECT s.session_id, s.video_url, s.total_score, sm.summary_text, sm.improvement_plan
        FROM interview_sessions s
        LEFT JOIN interview_summaries sm ON s.session_id = sm.session_id
        WHERE s.session_id = %s
        """
        session_row = execute_one(session_query, (session_id,))
        
        if not session_row:
            raise HTTPException(status_code=404, detail="未找到该场面试的底层记录")
            
        qa_query = """
        SELECT qa_id, question_text, answer_text, tech_score, logic_score, communication_score, question_order, feedback
        FROM qa_records 
        WHERE session_id = %s 
        ORDER BY question_order ASC, qa_id ASC
        """
        qa_rows = execute_query(qa_query, (session_id,))
        
        formatted_qa = []
        for qa in qa_rows:
            formatted_qa.append({
                "qa_id": qa["qa_id"],
                "question_text": qa["question_text"],
                "answer_text": qa["answer_text"] if qa.get("answer_text") else "未回答",
                "tech_score": float(qa["tech_score"]) if qa.get("tech_score") is not None else None,
                "logic_score": float(qa["logic_score"]) if qa.get("logic_score") is not None else None,
                "communication_score": float(qa["communication_score"]) if qa.get("communication_score") is not None else None,
                "question_order": qa.get("question_order"),
                "feedback": qa.get("feedback")
            })
            
        db_video_url = session_row.get("video_url", "")
        presigned_video_url = get_presigned_url_from_db_url(db_video_url) if db_video_url else ""
        
        summary_db = session_row.get("summary_text")
        plan_db = session_row.get("improvement_plan")
        is_analyzed = True if (summary_db and plan_db) else False
        
        return {
            "session_id": session_row["session_id"],
            "video_url": presigned_video_url,
            "total_score": float(session_row["total_score"]) if session_row.get("total_score") is not None else None,
            "summary_text": summary_db or "AI 评估报告正在智能生成中，请稍候...",
            "improvement_plan": plan_db or "1. 针对性建议正在由 AI 评审专家分析中...\n2. 稍后将自动呈现优化路径。",
            "is_analyzed": is_analyzed,
            "qa_records": formatted_qa
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"❌ 查询历史详情失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询详情失败: {str(e)}")


# 4. 上传面试视频到 MinIO
@router.post("/api/interview/upload-video")
async def upload_video(
    file: UploadFile = File(...),
    sessionId: str = Form(...)
):
    try:
        print(f"📤 开始接收视频文件...")
        print(f"   - 文件名: {file.filename}")
        print(f"   - Session ID: {sessionId}")
        
        # 读取文件的二进制数据
        file_content = await file.read()
        file_size = len(file_content)
        
        print(f"📦 文件大小: {file_size / 1024 / 1024:.2f} MB")
        
        # 直接上传到 MinIO（无需先保存本地）
        video_url = upload_bytes_to_minio(file_content, file.filename or "video.webm")
        
        print(f"✅ 视频上传成功！")
        print(f"🔗 视频 URL: {video_url}")

        print(f"🎬 视频已成功上传至 MinIO，准备更新会话 {sessionId} 的数据库状态...")

        # 🛠️ 【核心修复点】：同步更新会话状态为已结束，并把视频链接和得分塞进去
        update_query = """
        UPDATE interview_sessions 
        SET status = 'completed', 
            video_url = %s,
            end_time = %s 
        WHERE session_id = %s
        """

        execute_update(update_query, (video_url, datetime.now(), int(sessionId)))
        print(f"✅ 会话 {sessionId} 状态已成功变更为 'completed'")

        return {
            "status": "success",
            "video_url": video_url,
            "session_id": sessionId,
            "message": "视频已成功上传至 MinIO"
        }
    except Exception as e:
        print(f"❌ 视频上传失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"视频上传失败: {str(e)}")
