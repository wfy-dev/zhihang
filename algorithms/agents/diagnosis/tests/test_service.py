import unittest

from algorithms.agents.diagnosis.service import build_diagnosis_report
from algorithms.agents.interviewer.service import build_interview_session


class DiagnosisServiceTest(unittest.TestCase):
    def test_build_diagnosis_report_should_return_required_fields(self) -> None:
        interview_session = build_interview_session(
            user_id="1001",
            target_job_title="后端开发工程师",
            request_id="req_diag_001",
        )
        payload = build_diagnosis_report(
            interview_session=interview_session,
            user_id="1001",
            target_job_title="后端开发工程师",
            request_id="req_diag_001",
        )
        for key in (
            "report_id",
            "session_id",
            "user_id",
            "generated_at",
            "overall_score",
            "dimension_scores",
            "top_gap_dimensions",
            "improvement_suggestions",
        ):
            self.assertIn(key, payload)
        self.assertGreaterEqual(len(payload["top_gap_dimensions"]), 1)
        self.assertGreaterEqual(len(payload["improvement_suggestions"]), 1)

    def test_build_diagnosis_report_should_raise_on_empty_session(self) -> None:
        with self.assertRaises(ValueError):
            build_diagnosis_report(
                interview_session={},
                user_id="1001",
                target_job_title="后端开发工程师",
                request_id="req_diag_002",
            )

    def test_build_diagnosis_report_should_use_job_profile_expected_scores(self) -> None:
        interview_session = {
            "session_id": "sess_profile_001",
            "overall_score": 60.0,
            "dimension_scores": {
                "professional_skill": 60.0,
                "project_experience": 60.0,
                "communication": 60.0,
                "learning_ability": 60.0,
                "pressure_resistance": 60.0,
            },
        }
        payload = build_diagnosis_report(
            interview_session=interview_session,
            user_id="1001",
            target_job_title="Python后端开发工程师",
            request_id="req_diag_profile_001",
        )

        gap_by_dimension = {item["dimension"]: item for item in payload["gap_details"]}
        self.assertEqual(gap_by_dimension["professional_skill"]["expected_score"], 85.0)
        self.assertEqual(gap_by_dimension["learning_ability"]["expected_score"], 75.0)
        self.assertEqual(gap_by_dimension["career_fit"]["expected_score"], 80.0)
        self.assertEqual(gap_by_dimension["career_fit"]["current_score"], 60.0)
        self.assertEqual(payload["top_gap_dimensions"][:2], ["professional_skill", "career_fit"])


if __name__ == "__main__":
    unittest.main()
