import unittest

from algorithms.agents.interviewer.service import build_interview_session


class InterviewerServiceTest(unittest.TestCase):
    def test_build_interview_session_should_return_required_fields(self) -> None:
        payload = build_interview_session(
            user_id="1001",
            target_job_title="后端开发工程师",
            request_id="req_test_001",
        )
        for key in (
            "session_id",
            "user_id",
            "target_job_title",
            "interview_mode",
            "difficulty",
            "started_at",
            "ended_at",
            "question_records",
            "overall_score",
            "dimension_scores",
        ):
            self.assertIn(key, payload)
        self.assertEqual(payload["user_id"], "1001")
        self.assertGreaterEqual(len(payload["question_records"]), 1)
        self.assertIsInstance(payload["dimension_scores"], dict)

    def test_build_interview_session_should_raise_on_invalid_input(self) -> None:
        with self.assertRaises(ValueError):
            build_interview_session(user_id="", target_job_title="后端", request_id="req")

    def test_build_interview_session_should_use_profile_difficulty(self) -> None:
        payload = build_interview_session(
            user_id="1001",
            target_job_title="测试开发工程师",
            request_id="req_test_002",
        )
        self.assertEqual(payload["difficulty"], "easy")
        self.assertGreaterEqual(len(payload["question_records"]), 3)

    def test_build_interview_session_should_add_pressure_question_for_hard_role(self) -> None:
        payload = build_interview_session(
            user_id="1001",
            target_job_title="算法工程师",
            request_id="req_test_003",
        )
        self.assertEqual(payload["difficulty"], "hard")
        phases = [item["phase"] for item in payload["question_records"]]
        self.assertIn("pressure_simulation", phases)
        self.assertGreaterEqual(len(payload["question_records"]), 4)


if __name__ == "__main__":
    unittest.main()
