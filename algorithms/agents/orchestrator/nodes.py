from __future__ import annotations

from datetime import datetime, timezone
from importlib import import_module
from time import perf_counter
from typing import Any, Callable
from uuid import uuid4

from algorithms.agents.common.ability_dimensions import normalize_dimension_scores
from algorithms.agents.common.schema_validator import validate_with_schema

from .state import OrchestratorState
_MAX_NODE_RETRIES = 1
_INTERVIEWER_SERVICE_MODULE = 'algorithms.agents.interviewer.service'
_DIAGNOSIS_SERVICE_MODULE = 'algorithms.agents.diagnosis.service'
_PLANNER_SERVICE_MODULE = 'algorithms.agents.planner.service'


def run_interviewer_node(state: OrchestratorState) -> OrchestratorState:
    return _run_with_observability(state, 'interviewer', _run_interviewer_core)


def _run_interviewer_core(state: OrchestratorState) -> OrchestratorState:
    builder = _load_external_builder(_INTERVIEWER_SERVICE_MODULE, 'build_interview_session')
    if builder is not None:
        session_payload = builder(
            user_id=state['user_id'],
            target_job_title=state['target_job_title'],
            request_id=state['request_id'],
        )
        if not isinstance(session_payload, dict):
            raise ValueError('build_interview_session 必须返回 dict。')
    else:
        session_payload = _build_default_interview_session(state)
    validate_with_schema(session_payload, 'interview-session-record.v1.schema.json')
    state['interview_session'] = session_payload
    return state


def run_diagnosis_node(state: OrchestratorState) -> OrchestratorState:
    return _run_with_observability(state, 'diagnosis', _run_diagnosis_core)


def _run_diagnosis_core(state: OrchestratorState) -> OrchestratorState:
    builder = _load_external_builder(_DIAGNOSIS_SERVICE_MODULE, 'build_diagnosis_report')
    if builder is not None:
        diagnosis_payload = builder(
            interview_session=state.get('interview_session') or {},
            user_id=state['user_id'],
            target_job_title=state['target_job_title'],
            request_id=state['request_id'],
        )
        if not isinstance(diagnosis_payload, dict):
            raise ValueError('build_diagnosis_report 必须返回 dict。')
    else:
        diagnosis_payload = _build_default_diagnosis_report(state)
    validate_with_schema(diagnosis_payload, 'diagnosis-report.v1.schema.json')
    state['diagnosis_report'] = diagnosis_payload
    return state


def run_planner_node(state: OrchestratorState) -> OrchestratorState:
    return _run_with_observability(state, 'planner', _run_planner_core)


def _run_planner_core(state: OrchestratorState) -> OrchestratorState:
    builder = _load_external_builder(_PLANNER_SERVICE_MODULE, 'build_learning_path')
    if builder is not None:
        learning_path_payload = builder(
            diagnosis_report=state.get('diagnosis_report') or {},
            user_id=state['user_id'],
            target_job_title=state['target_job_title'],
            request_id=state['request_id'],
        )
        if not isinstance(learning_path_payload, dict):
            raise ValueError('build_learning_path 必须返回 dict。')
    else:
        learning_path_payload = _build_default_learning_path(state)
    validate_with_schema(learning_path_payload, 'learning-path.v1.schema.json')
    state['learning_path'] = learning_path_payload
    return state


def _load_external_builder(module_name: str, symbol_name: str) -> Callable[..., Any] | None:
    try:
        module = import_module(module_name)
    except Exception:
        return None
    candidate = getattr(module, symbol_name, None)
    if not callable(candidate):
        return None
    return candidate


def _build_default_interview_session(state: OrchestratorState) -> dict[str, Any]:
    now = _iso_now()
    return {
        'session_id': f'sess_{uuid4().hex[:12]}',
        'user_id': state['user_id'],
        'target_job_title': state['target_job_title'],
        'interview_mode': 'text',
        'difficulty': 'medium',
        'started_at': now,
        'ended_at': now,
        'question_records': [
            {
                'question_id': f'q_{uuid4().hex[:8]}',
                'phase': 'self_intro',
                'question': '请做一个 1 分钟自我介绍，并突出与目标岗位最相关的经历。',
                'answer': '我主要负责后端接口开发与缓存优化，过去项目中主导过高并发场景治理。',
                'score': 78,
                'feedback': '表达较清晰，建议补充具体量化结果。',
                'asked_at': now,
                'answered_at': now,
            }
        ],
        'transcript': [
            {'speaker': 'interviewer', 'content': '请做一个 1 分钟自我介绍。', 'timestamp': now},
            {'speaker': 'candidate', 'content': '我主要做后端开发，擅长 Python 与缓存优化。', 'timestamp': now},
        ],
        'overall_score': 78,
        'dimension_scores': normalize_dimension_scores(
            {
                'professional_skill': 80,
                'project_experience': 72,
                'communication': 76,
                'learning_ability': 82,
                'pressure_resilience': 70,
            },
            fill_missing=False,
        ),
    }


def _build_default_diagnosis_report(state: OrchestratorState) -> dict[str, Any]:
    now = _iso_now()
    interview_session = state.get('interview_session') or {}
    score_map = normalize_dimension_scores(interview_session.get('dimension_scores', {}), fill_missing=True)
    return {
        'report_id': f'diag_{uuid4().hex[:12]}',
        'session_id': str(interview_session.get('session_id', '')),
        'user_id': state['user_id'],
        'generated_at': now,
        'overall_score': float(interview_session.get('overall_score', 0)),
        'dimension_scores': {
            'professional_skill': score_map.get('professional_skill', 0),
            'project_experience': score_map.get('project_experience', 0),
            'communication': score_map.get('communication', 0),
            'learning_ability': score_map.get('learning_ability', 0),
            'pressure_resistance': score_map.get('pressure_resistance', 0),
        },
        'top_gap_dimensions': ['project_experience', 'pressure_resistance'],
        'gap_details': [
            {
                'dimension': 'project_experience',
                'current_score': score_map.get('project_experience', 0),
                'expected_score': 82,
                'gap_score': max(82 - score_map.get('project_experience', 0), 0),
            },
            {
                'dimension': 'pressure_resistance',
                'current_score': score_map.get('pressure_resistance', 0),
                'expected_score': 78,
                'gap_score': max(78 - score_map.get('pressure_resistance', 0), 0),
            },
        ],
        'improvement_suggestions': [
            {
                'dimension': 'project_experience',
                'title': '补齐项目深挖证据',
                'action_items': [
                    '补充一个高并发项目复盘，明确问题、方案与效果指标。',
                    '用 STAR 结构准备 2 个项目讲述模板。',
                ],
            },
            {
                'dimension': 'pressure_resistance',
                'title': '强化高压场景表达',
                'action_items': [
                    '每周进行 1 次限时问答训练，记录答题时间与结构。',
                ],
            },
        ],
        'updated_profile': {'target_role': state['target_job_title']},
    }


def _build_default_learning_path(state: OrchestratorState) -> dict[str, Any]:
    now = _iso_now()
    return {
        'plan_id': f'plan_{uuid4().hex[:12]}',
        'user_id': state['user_id'],
        'target_job_title': state['target_job_title'],
        'generated_at': now,
        'total_weeks': 4,
        'estimated_total_hours': 24.0,
        'expected_match_improvement': '预计 4 周后岗位匹配度提升 8%-15%',
        'weeks': [
            {
                'week': 1,
                'theme': '项目经验补强',
                'milestone': '完成 1 份可展示项目复盘',
                'tasks': [
                    {
                        'task_id': f'task_{uuid4().hex[:10]}',
                        'title': '完成高并发项目复盘',
                        'resource_type': 'project',
                        'resource_id': 'proj_backend_replay_001',
                        'estimated_hours': 6.0,
                        'notes': '聚焦瓶颈定位、方案选型和指标结果',
                    }
                ],
            },
            {
                'week': 2,
                'theme': '表达训练',
                'milestone': '形成两套 STAR 项目讲述稿',
                'tasks': [
                    {
                        'task_id': f'task_{uuid4().hex[:10]}',
                        'title': 'STAR 结构化表达训练',
                        'resource_type': 'practice',
                        'resource_id': 'practice_star_002',
                        'estimated_hours': 4.0,
                        'notes': '对照诊断报告逐条优化',
                    }
                ],
            },
        ],
    }


def aggregate_result_node(state: OrchestratorState) -> OrchestratorState:
    failed_node = state.get('failed_node')
    errors = state.get('errors', [])
    status = 'ok'
    if failed_node:
        status = 'failed'
    elif errors:
        status = 'partial'

    observability_payload = {
        'request_id': state['request_id'],
        'node_timings_ms': state.get('node_timings_ms', {}),
        'failed_node': failed_node,
        'retry_logs': state.get('retry_logs', []),
    }
    result_payload = {
        'request_id': state['request_id'],
        'status': status,
        'user_id': state['user_id'],
        'target_job_title': state['target_job_title'],
        'started_at': state['started_at'],
        'interview_session': state['interview_session'],
        'diagnosis_report': state['diagnosis_report'],
        'learning_path': state['learning_path'],
        'errors': errors,
        'observability': observability_payload,
    }
    state['result'] = result_payload
    return state


def _run_with_observability(
    state: OrchestratorState,
    node_name: str,
    runner: Callable[[OrchestratorState], OrchestratorState],
) -> OrchestratorState:
    attempt = 0
    while attempt <= _MAX_NODE_RETRIES:
        attempt += 1
        started = perf_counter()
        try:
            updated_state = runner(state)
            duration_ms = round((perf_counter() - started) * 1000, 2)
            _record_timing(updated_state, node_name, duration_ms)
            _append_retry_log(updated_state, node_name, attempt, duration_ms, 'success', None)
            return updated_state
        except Exception as exc:
            duration_ms = round((perf_counter() - started) * 1000, 2)
            _record_timing(state, node_name, duration_ms)
            should_retry = attempt <= _MAX_NODE_RETRIES
            log_status = 'retrying' if should_retry else 'failed'
            _append_retry_log(state, node_name, attempt, duration_ms, log_status, str(exc))
            if should_retry:
                continue
            state.setdefault('errors', []).append(f'[{node_name}] {exc}')
            state['failed_node'] = node_name
            return state
    return state


def _record_timing(state: OrchestratorState, node_name: str, duration_ms: float) -> None:
    timings = state.setdefault('node_timings_ms', {})
    current = float(timings.get(node_name, 0.0))
    timings[node_name] = round(current + duration_ms, 2)


def _append_retry_log(
    state: OrchestratorState,
    node_name: str,
    attempt: int,
    duration_ms: float,
    status: str,
    error: str | None,
) -> None:
    logs = state.setdefault('retry_logs', [])
    logs.append(
        {
            'node': node_name,
            'attempt': attempt,
            'status': status,
            'duration_ms': duration_ms,
            'error': error,
            'timestamp': _iso_now(),
        }
    )

def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

