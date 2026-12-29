from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, TypedDict
from uuid import uuid4
try:
    from typing import NotRequired
except ImportError:
    from typing_extensions import NotRequired


class WorkflowInput(TypedDict):
    user_id: str
    target_job_title: str
    request_id: NotRequired[str]


class OrchestratorState(TypedDict):
    request_id: str
    user_id: str
    target_job_title: str
    started_at: str
    interview_session: dict[str, Any] | None
    diagnosis_report: dict[str, Any] | None
    learning_path: dict[str, Any] | None
    errors: list[str]
    node_timings_ms: dict[str, float]
    retry_logs: list[dict[str, Any]]
    failed_node: str | None
    result: dict[str, Any] | None


def build_initial_state(payload: WorkflowInput) -> OrchestratorState:
    if not isinstance(payload, dict):
        raise ValueError('payload 必须是字典')

    user_id = _normalize_required_text(payload.get('user_id'), 'user_id')
    target_job_title = _normalize_required_text(payload.get('target_job_title'), 'target_job_title', max_length=100)
    request_id = _normalize_optional_text(payload.get('request_id'), field_name='request_id', max_length=64) or f'req_{uuid4().hex[:12]}'
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    return OrchestratorState(
        request_id=request_id,
        user_id=user_id,
        target_job_title=target_job_title,
        started_at=now,
        interview_session=None,
        diagnosis_report=None,
        learning_path=None,
        errors=[],
        node_timings_ms={},
        retry_logs=[],
        failed_node=None,
        result=None,
    )


def _normalize_required_text(value: Any, field_name: str, *, max_length: int | None = None) -> str:
    text = _normalize_optional_text(value, field_name=field_name, max_length=max_length)
    if text is None:
        raise ValueError(f'{field_name} 不能为空。')
    return text


def _normalize_optional_text(
    value: Any,
    *,
    field_name: str | None = None,
    max_length: int | None = None,
) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if max_length is not None and len(text) > max_length:
        label = field_name or '字段'
        raise ValueError(f'{label} 长度不能超过 {max_length}。')
    return text

