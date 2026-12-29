from __future__ import annotations

import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .graph import run_orchestrator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("orchestrator")

app = FastAPI(title='Zhihang Orchestrator Agent (MVP)', version='0.1.0')


class InvokeRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    user_id: str = Field(min_length=1)
    target_job_title: str = Field(min_length=1, max_length=100)
    request_id: str | None = Field(default=None, max_length=64)


@app.get('/health')
def health() -> dict[str, str]:
    return {'status': 'ok', 'module': 'agents-orchestrator', 'mode': 'single-process-mvp'}


@app.post('/invoke')
def invoke(payload: InvokeRequest) -> dict:
    logger.info("=" * 80)
    logger.info("[Orchestrator] ===== 收到请求 =====")
    logger.info(f"[Orchestrator] user_id: {payload.user_id}")
    logger.info(f"[Orchestrator] target_job_title: {payload.target_job_title}")
    logger.info(f"[Orchestrator] request_id: {payload.request_id}")
    
    try:
        request_payload = payload.model_dump(exclude_none=True)
        result = run_orchestrator(request_payload)
        
        logger.info("[Orchestrator] ===== 处理完成，准备返回 =====")
        logger.info(f"[Orchestrator] 返回结果类型: {type(result)}")
        if isinstance(result, dict):
            # 检查是否有 interview_session
            if 'interview_session' in result:
                session = result['interview_session']
                if isinstance(session, dict):
                    logger.info(f"[Orchestrator] interview_session.current_stage: {session.get('current_stage')}")
                    logger.info(f"[Orchestrator] interview_session.difficulty: {session.get('difficulty')}")
                    if 'question_records' in session and len(session['question_records']) > 0:
                        last_q = session['question_records'][-1]
                        logger.info(f"[Orchestrator] 最后一个问题的 phase: {last_q.get('phase')}")
        
        logger.info("=" * 80)
        return result
        
    except ValueError as exc:
        logger.error(f"[Orchestrator] ❌ ValueError: {exc}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.error(f"[Orchestrator] ❌ Exception: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f'orchestrator invoke failed: {exc}') from exc

