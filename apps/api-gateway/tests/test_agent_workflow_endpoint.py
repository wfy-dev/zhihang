import sys
from pathlib import Path
import unittest
from unittest.mock import patch

from fastapi import HTTPException

API_GATEWAY_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(API_GATEWAY_ROOT) not in sys.path:
    sys.path.insert(0, str(API_GATEWAY_ROOT))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import app.main as gateway_main
from app.models import InterviewWorkflowHistoryItem, InterviewWorkflowRequest

class _DummyClient:
    host = "127.0.0.1"


class _DummyRequest:
    client = _DummyClient()


def _build_valid_workflow_result(payload: dict[str, str]) -> dict:
    request_id = payload.get("request_id", "req_default")
    user_id = payload["user_id"]
    target_job_title = payload["target_job_title"]
    dimension_scores = {
        "professional_skill": 78.0,
        "project_experience": 74.0,
        "communication": 80.0,
        "learning_ability": 82.0,
        "pressure_resistance": 76.0,
    }
    return {
        "request_id": request_id,
        "status": "ok",
        "user_id": user_id,
        "target_job_title": target_job_title,
        "started_at": "2026-05-26T00:00:00+00:00",
        "interview_session": {
            "session_id": "sess_001",
            "user_id": user_id,
            "target_job_title": target_job_title,
            "interview_mode": "text",
            "difficulty": "medium",
            "started_at": "2026-05-26T00:00:00+00:00",
            "ended_at": "2026-05-26T00:30:00+00:00",
            "question_records": [
                {
                    "question_id": "q_001",
                    "phase": "introduction",
                    "question": "请做一下自我介绍",
                    "answer": "我有三年前后端开发经验，主栈是 Python 与 FastAPI。",
                    "score": 80.0,
                    "feedback": "表达清晰，结构完整。",
                    "asked_at": "2026-05-26T00:01:00+00:00",
                    "answered_at": "2026-05-26T00:02:00+00:00",
                }
            ],
            "overall_score": 78.0,
            "dimension_scores": dimension_scores,
        },
        "diagnosis_report": {
            "report_id": "diag_001",
            "session_id": "sess_001",
            "user_id": user_id,
            "generated_at": "2026-05-26T00:35:00+00:00",
            "overall_score": 78.0,
            "dimension_scores": dimension_scores,
            "top_gap_dimensions": ["project_experience"],
            "improvement_suggestions": [
                {
                    "dimension": "project_experience",
                    "title": "补齐项目复盘表达",
                    "action_items": [
                        "整理一个项目 STAR 案例",
                        "针对性能优化结果准备量化指标",
                    ],
                }
            ],
        },
        "learning_path": {
            "plan_id": "plan_001",
            "user_id": user_id,
            "target_job_title": target_job_title,
            "generated_at": "2026-05-26T00:36:00+00:00",
            "total_weeks": 1,
            "estimated_total_hours": 6.0,
            "weeks": [
                {
                    "week": 1,
                    "theme": "项目表达强化",
                    "milestone": "能在 3 分钟内讲清一个核心项目",
                    "tasks": [
                        {
                            "task_id": "task_001",
                            "title": "完成 STAR 项目陈述稿",
                            "resource_type": "practice",
                            "estimated_hours": 2.0,
                        }
                    ],
                }
            ],
        },
        "errors": [],
        "observability": {
            "request_id": request_id,
            "node_timings_ms": {"interviewer": 1.23, "diagnosis": 0.88, "planner": 0.77},
            "failed_node": None,
            "retry_logs": [],
        },
    }


class AgentWorkflowEndpointTest(unittest.TestCase):
    def tearDown(self) -> None:
        gateway_main._ORCHESTRATOR_RUNNER = None
        gateway_main._ORCHESTRATOR_LOAD_ERROR = None

    def test_run_interview_workflow_success(self) -> None:
        def fake_runner(payload: dict[str, str]) -> dict:
            return _build_valid_workflow_result(payload)

        with patch.object(gateway_main, "_load_orchestrator_runner", return_value=fake_runner), patch.object(
            gateway_main,
            "_persist_interview_workflow_result_safe",
            return_value=None,
        ):
            response = gateway_main.run_interview_workflow(
                payload=InterviewWorkflowRequest(
                    target_job_title="后端开发工程师",
                    request_id="req_test_001",
                ),
                request=_DummyRequest(),
                current_user={"user_id": 1001, "role_type": "job_seeker"},
            )

        self.assertEqual(response.status, "ok")
        self.assertEqual(response.request_id, "req_test_001")
        self.assertEqual(response.user_id, "1001")
        self.assertEqual(response.target_job_title, "后端开发工程师")
        self.assertEqual(response.errors, [])
        self.assertIsNotNone(response.observability)
        self.assertIn("interviewer", response.observability.get("node_timings_ms", {}))

    def test_run_interview_workflow_should_reject_non_jobseeker_role(self) -> None:
        with self.assertRaises(HTTPException) as context:
            gateway_main.run_interview_workflow(
                payload=InterviewWorkflowRequest(target_job_title="后端开发工程师"),
                request=_DummyRequest(),
                current_user={"user_id": 1002, "role_type": "hr"},
            )
        self.assertEqual(context.exception.status_code, 403)

    def test_run_interview_workflow_should_raise_503_when_orchestrator_unavailable(self) -> None:
        with patch.object(gateway_main, "_load_orchestrator_runner", return_value=None):
            gateway_main._ORCHESTRATOR_LOAD_ERROR = "missing dependency"
            with self.assertRaises(HTTPException) as context:
                gateway_main.run_interview_workflow(
                    payload=InterviewWorkflowRequest(target_job_title="后端开发工程师"),
                    request=_DummyRequest(),
                    current_user={"user_id": 1003, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 503)
        self.assertIn("missing dependency", str(context.exception.detail))

    def test_run_interview_workflow_should_reject_blank_target_job_title(self) -> None:
        with self.assertRaises(HTTPException) as context:
            gateway_main.run_interview_workflow(
                payload=InterviewWorkflowRequest(target_job_title="   "),
                request=_DummyRequest(),
                current_user={"user_id": 1004, "role_type": "job_seeker"},
            )
        self.assertEqual(context.exception.status_code, 400)

    def test_run_interview_workflow_should_downgrade_to_partial_when_persist_fails(self) -> None:
        def fake_runner(payload: dict[str, str]) -> dict:
            return _build_valid_workflow_result(payload)

        with patch.object(gateway_main, "_load_orchestrator_runner", return_value=fake_runner), patch.object(
            gateway_main,
            "_persist_interview_workflow_result_safe",
            return_value="智能体编排结果落库失败：mock db unavailable",
        ):
            response = gateway_main.run_interview_workflow(
                payload=InterviewWorkflowRequest(
                    target_job_title="后端开发工程师",
                    request_id="req_test_partial_001",
                ),
                request=_DummyRequest(),
                current_user={"user_id": 1005, "role_type": "job_seeker"},
            )

        self.assertEqual(response.status, "partial")
        self.assertTrue(response.errors)
        self.assertIn("落库失败", response.errors[-1])

    def test_run_interview_workflow_should_raise_500_when_contract_invalid(self) -> None:
        def fake_runner(payload: dict[str, str]) -> dict:
            result = _build_valid_workflow_result(payload)
            result["learning_path"]["weeks"] = []
            return result

        with patch.object(gateway_main, "_load_orchestrator_runner", return_value=fake_runner), patch.object(
            gateway_main,
            "_persist_interview_workflow_result_safe",
            return_value=None,
        ) as persist_mock:
            with self.assertRaises(HTTPException) as context:
                gateway_main.run_interview_workflow(
                    payload=InterviewWorkflowRequest(
                        target_job_title="后端开发工程师",
                        request_id="req_test_contract_invalid",
                    ),
                    request=_DummyRequest(),
                    current_user={"user_id": 1006, "role_type": "job_seeker"},
                )

        self.assertEqual(context.exception.status_code, 500)
        self.assertIn("智能体编排输出不符合契约", str(context.exception.detail))
        persist_mock.assert_not_called()

    def test_list_interview_workflow_history_success(self) -> None:
        mock_items = [
            InterviewWorkflowHistoryItem(
                request_id="req_hist_001",
                status="ok",
                user_id="1001",
                target_job_title="后端开发工程师",
                started_at="2026-05-26T00:00:00+00:00",
                interview_session={"session_id": "sess_001"},
                diagnosis_report={"report_id": "diag_001"},
                learning_path={"plan_id": "plan_001"},
                errors=[],
                observability={"node_timings_ms": {"interviewer": 1.2}},
                invoked_at="2026-05-26T00:40:00+00:00",
            )
        ]
        with patch.object(
            gateway_main,
            "_query_interview_workflow_history",
            return_value=(mock_items, 1),
        ):
            response = gateway_main.list_interview_workflow_history(
                current_user={"user_id": 1001, "role_type": "job_seeker"},
                page=1,
                page_size=10,
            )

        self.assertEqual(response.total, 1)
        self.assertEqual(len(response.items), 1)
        self.assertEqual(response.items[0].request_id, "req_hist_001")
        self.assertEqual(response.items[0].target_job_title, "后端开发工程师")

    def test_list_interview_workflow_history_should_reject_non_jobseeker_role(self) -> None:
        with self.assertRaises(HTTPException) as context:
            gateway_main.list_interview_workflow_history(
                current_user={"user_id": 2001, "role_type": "hr"},
                page=1,
                page_size=10,
            )
        self.assertEqual(context.exception.status_code, 403)

    def test_list_interview_workflow_history_empty(self) -> None:
        with patch.object(
            gateway_main,
            "_query_interview_workflow_history",
            return_value=([], 0),
        ):
            response = gateway_main.list_interview_workflow_history(
                current_user={"user_id": 1002, "role_type": "job_seeker"},
                page=1,
                page_size=10,
            )

        self.assertEqual(response.total, 0)
        self.assertEqual(response.items, [])


if __name__ == "__main__":
    unittest.main()
