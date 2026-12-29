import sys
from pathlib import Path
import asyncio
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
from app.models import (
    InterviewChatActionRequest,
    InterviewChatMessageRequest,
    InterviewChatReportResponse,
    InterviewChatSessionCreateRequest,
    InterviewChatSessionSnapshot,
)


class _DummyClient:
    host = "127.0.0.1"


class _DummyRequest:
    client = _DummyClient()


def _build_session_snapshot(session_id: int = 901) -> InterviewChatSessionSnapshot:
    return InterviewChatSessionSnapshot.model_validate(
        {
            "session_id": session_id,
            "request_id": f"chat_req_{session_id}",
            "user_id": "1001",
            "target_job_title": "后端开发工程师",
            "status": "in_progress",
            "interview_mode": "text",
            "current_stage": "self_intro",
            "started_at": "2026-05-28T03:00:00+00:00",
            "ended_at": None,
            "total_answered": 1,
            "total_questions": 2,
            "can_finalize": False,
            "pending_question_order": 2,
            "messages": [
                {
                    "role": "interviewer",
                    "content": "请做一个简短自我介绍。",
                    "timestamp": "2026-05-28T03:00:10+00:00",
                    "phase": "self_intro",
                    "question_order": 1,
                },
                {
                    "role": "candidate",
                    "content": "我有三年 Python 后端经验。",
                    "timestamp": "2026-05-28T03:00:20+00:00",
                    "phase": "self_intro",
                    "question_order": 1,
                },
            ],
            "latest_feedback": {
                "score": 78.0,
                "feedback": "回答较完整，建议补充指标。",
                "dimension_hint": "沟通表达",
            },
        }
    )


def _build_report(session_id: int = 901) -> InterviewChatReportResponse:
    return InterviewChatReportResponse.model_validate(
        {
            "request_id": f"chat_req_{session_id}",
            "status": "ok",
            "user_id": "1001",
            "target_job_title": "后端开发工程师",
            "started_at": "2026-05-28T03:00:00+00:00",
            "interview_session": {"session_id": f"sess_chat_{session_id}"},
            "diagnosis_report": {"report_id": "diag_chat_001"},
            "learning_path": {"plan_id": "plan_chat_001"},
            "errors": [],
            "observability": {"source": "interview_chat"},
            "session_id": session_id,
        }
    )


class InterviewChatEndpointTest(unittest.TestCase):
    def test_create_interview_chat_session_success(self) -> None:
        expected_snapshot = _build_session_snapshot(1001)
        with patch.object(
            gateway_main,
            "_create_interview_chat_session_for_user",
            return_value=expected_snapshot,
        ) as create_mock:
            response = gateway_main.create_interview_chat_session(
                payload=InterviewChatSessionCreateRequest(
                    target_job_title="后端开发工程师",
                    request_id="chat_req_1001",
                    interview_mode="text",
                ),
                request=_DummyRequest(),
                current_user={"user_id": 1001, "role_type": "job_seeker"},
            )

        self.assertEqual(response.session_id, 1001)
        self.assertEqual(response.current_stage, "self_intro")
        create_mock.assert_called_once()

    def test_create_interview_chat_session_should_reject_non_jobseeker_role(self) -> None:
        with self.assertRaises(HTTPException) as context:
            gateway_main.create_interview_chat_session(
                payload=InterviewChatSessionCreateRequest(target_job_title="后端开发工程师"),
                request=_DummyRequest(),
                current_user={"user_id": 2001, "role_type": "hr"},
            )
        self.assertEqual(context.exception.status_code, 403)

    def test_create_interview_chat_session_should_map_value_error_to_400(self) -> None:
        with patch.object(
            gateway_main,
            "_create_interview_chat_session_for_user",
            side_effect=ValueError("target_job_title 不能为空。"),
        ):
            with self.assertRaises(HTTPException) as context:
                gateway_main.create_interview_chat_session(
                    payload=InterviewChatSessionCreateRequest(target_job_title="后端开发工程师"),
                    request=_DummyRequest(),
                    current_user={"user_id": 1001, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 400)

    def test_send_interview_chat_message_success(self) -> None:
        expected_snapshot = _build_session_snapshot(1002)
        with patch.object(
            gateway_main,
            "_submit_interview_chat_message_for_user",
            return_value=(expected_snapshot, "第 2 题：请描述你的项目优化过程。"),
        ):
            response = gateway_main.send_interview_chat_message(
                session_id=1002,
                payload=InterviewChatMessageRequest(answer="我通过索引优化把查询耗时降低了 40%。"),
                request=_DummyRequest(),
                current_user={"user_id": 1001, "role_type": "job_seeker"},
            )

        self.assertEqual(response.session.session_id, 1002)
        self.assertIsNotNone(response.next_question)

    def test_send_interview_chat_message_should_map_lookup_error_to_404(self) -> None:
        with patch.object(
            gateway_main,
            "_submit_interview_chat_message_for_user",
            side_effect=LookupError("会话不存在。"),
        ):
            with self.assertRaises(HTTPException) as context:
                gateway_main.send_interview_chat_message(
                    session_id=404,
                    payload=InterviewChatMessageRequest(answer="test answer"),
                    request=_DummyRequest(),
                    current_user={"user_id": 1001, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 404)

    def test_operate_interview_chat_session_should_map_runtime_error_to_409(self) -> None:
        with patch.object(
            gateway_main,
            "_operate_interview_chat_session_for_user",
            side_effect=RuntimeError("会话已暂停，请先执行 resume。"),
        ):
            with self.assertRaises(HTTPException) as context:
                gateway_main.operate_interview_chat_session(
                    session_id=1003,
                    payload=InterviewChatActionRequest(action="hint"),
                    request=_DummyRequest(),
                    current_user={"user_id": 1001, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 409)

    def test_finalize_interview_chat_session_success(self) -> None:
        expected_report = _build_report(1004)
        with patch.object(
            gateway_main,
            "_finalize_interview_chat_session_for_user",
            return_value=expected_report,
        ):
            response = gateway_main.finalize_interview_chat_session(
                session_id=1004,
                request=_DummyRequest(),
                current_user={"user_id": 1001, "role_type": "job_seeker"},
            )

        self.assertEqual(response.session_id, 1004)
        self.assertEqual(response.status, "ok")
        self.assertEqual(response.errors, [])

    def test_get_interview_chat_report_should_map_lookup_error_to_404(self) -> None:
        with patch.object(
            gateway_main,
            "_get_interview_chat_report_for_user",
            side_effect=LookupError("当前会话暂无报告，请先执行 finalize。"),
        ):
            with self.assertRaises(HTTPException) as context:
                gateway_main.get_interview_chat_report(
                    session_id=1005,
                    current_user={"user_id": 1001, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 404)

    def test_stream_interview_chat_session_events_should_return_snapshot_event(self) -> None:
        expected_snapshot = _build_session_snapshot(2001)
        with patch.object(
            gateway_main,
            "_get_interview_chat_session_for_user",
            return_value=expected_snapshot,
        ), patch.object(
            gateway_main,
            "_load_interview_chat_stream_state",
            return_value={"event_id": "2001:evt_snapshot", "session_snapshot": expected_snapshot},
        ):
            response = asyncio.run(
                gateway_main.stream_interview_chat_session_events(
                    session_id=2001,
                    current_user={"user_id": 1001, "role_type": "job_seeker"},
                    poll_interval=0.5,
                    max_events=1,
                    last_event_id=None,
                )
            )
            self.assertEqual(response.media_type, "text/event-stream")

            async def _collect_first_chunk() -> str:
                chunk = await response.body_iterator.__anext__()
                return chunk.decode("utf-8") if isinstance(chunk, bytes) else str(chunk)

            first_chunk = asyncio.run(_collect_first_chunk())
            self.assertIn("event: session_snapshot", first_chunk)
            self.assertIn("id: 2001:evt_snapshot", first_chunk)
            self.assertIn("\"session_id\": 2001", first_chunk)

    def test_stream_interview_chat_session_events_should_map_lookup_error_to_404(self) -> None:
        with patch.object(
            gateway_main,
            "_get_interview_chat_session_for_user",
            side_effect=LookupError("会话不存在。"),
        ):
            with self.assertRaises(HTTPException) as context:
                asyncio.run(
                    gateway_main.stream_interview_chat_session_events(
                        session_id=404,
                        current_user={"user_id": 1001, "role_type": "job_seeker"},
                        poll_interval=0.5,
                        max_events=1,
                        last_event_id=None,
                    )
                )
        self.assertEqual(context.exception.status_code, 404)

    def test_build_interview_chat_followup_focus_should_prioritize_metrics(self) -> None:
        focus = gateway_main._build_interview_chat_followup_focus(
            answer="我主导了缓存改造并推动上线。",
            phase="skill_probe",
            score=70.0,
        )
        self.assertIsNotNone(focus)
        self.assertIn("指标", str(focus))

    def test_build_interview_chat_question_should_add_followup_hint_when_score_low(self) -> None:
        question = gateway_main._build_interview_chat_question(
            target_job_title="后端开发工程师",
            phase="project_deep_dive",
            question_order=3,
            followup_focus="业务结果、量化影响与关键复盘",
            previous_score=72.0,
        )
        self.assertIn("追问重点", question)
        self.assertIn("量化影响", question)

    def test_build_interview_chat_question_should_use_extension_when_score_high(self) -> None:
        question = gateway_main._build_interview_chat_question(
            target_job_title="后端开发工程师",
            phase="project_deep_dive",
            question_order=3,
            followup_focus="可复制的方法论与边界条件",
            previous_score=88.0,
        )
        self.assertIn("延伸", question)
        self.assertNotIn("追问重点", question)


if __name__ == "__main__":
    unittest.main()
