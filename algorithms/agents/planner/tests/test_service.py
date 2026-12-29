import unittest
from unittest.mock import patch

from algorithms.agents.diagnosis.service import build_diagnosis_report
from algorithms.agents.interviewer.service import build_interview_session
from algorithms.agents.planner.service import build_learning_path


class PlannerServiceTest(unittest.TestCase):
    def test_build_learning_path_should_return_weeks_and_tasks(self) -> None:
        interview_session = build_interview_session(
            user_id="1001",
            target_job_title="后端开发工程师",
            request_id="req_plan_001",
        )
        diagnosis_report = build_diagnosis_report(
            interview_session=interview_session,
            user_id="1001",
            target_job_title="后端开发工程师",
            request_id="req_plan_001",
        )
        payload = build_learning_path(
            diagnosis_report=diagnosis_report,
            user_id="1001",
            target_job_title="后端开发工程师",
            request_id="req_plan_001",
        )
        for key in (
            "plan_id",
            "user_id",
            "target_job_title",
            "generated_at",
            "total_weeks",
            "estimated_total_hours",
            "weeks",
        ):
            self.assertIn(key, payload)
        self.assertGreaterEqual(payload["total_weeks"], 1)
        self.assertGreaterEqual(len(payload["weeks"]), 1)
        self.assertGreaterEqual(len(payload["weeks"][0]["tasks"]), 1)

    def test_build_learning_path_should_raise_on_empty_report(self) -> None:
        with self.assertRaises(ValueError):
            build_learning_path(
                diagnosis_report={},
                user_id="1001",
                target_job_title="后端开发工程师",
                request_id="req_plan_002",
            )

    @patch("algorithms.agents.planner.service.search_resources")
    def test_build_learning_path_should_use_gap_details_scores_for_resource_search(self, search_resources_mock) -> None:
        search_resources_mock.return_value = []
        diagnosis_report = {
            "top_gap_dimensions": [
                "communication",
                "project_experience",
                "communication",
                "pressure_resilience",
            ],
            "gap_details": [
                {"dimension": "communication", "gap_score": 26.0},
                {"dimension": "project_experience", "gap_score": 8.0},
                {"dimension": "pressure_resistance", "gap_score": 15.0},
            ],
        }

        payload = build_learning_path(
            diagnosis_report=diagnosis_report,
            user_id="1001",
            target_job_title="后端开发工程师",
            request_id="req_plan_003",
        )

        self.assertEqual(payload["total_weeks"], 3)
        self.assertEqual(len(search_resources_mock.call_args_list), 3)
        first_call = search_resources_mock.call_args_list[0]
        second_call = search_resources_mock.call_args_list[1]
        third_call = search_resources_mock.call_args_list[2]
        self.assertEqual(first_call.args[0], "communication")
        self.assertEqual(first_call.kwargs["gap_score"], 26.0)
        self.assertEqual(second_call.args[0], "project_experience")
        self.assertEqual(second_call.kwargs["gap_score"], 8.0)
        self.assertEqual(third_call.args[0], "pressure_resistance")
        self.assertEqual(third_call.kwargs["gap_score"], 15.0)


if __name__ == "__main__":
    unittest.main()
