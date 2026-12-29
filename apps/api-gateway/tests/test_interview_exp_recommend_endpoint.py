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
from app.models import InterviewExpRecommendRequest


class _DummyCursor:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class _DummyConnection:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def cursor(self):
        return _DummyCursor()


class _FakeRecommenderModule:
    def __init__(self, items, stats):
        self._items = items
        self._stats = stats

    def recommend_interview_experiences(self, **kwargs):  # noqa: ANN003
        _ = kwargs
        return self._items, self._stats


def _build_recommendation_item(exp_id: str = "exp_001") -> dict:
    return {
        "exp_id": exp_id,
        "title": "后端高并发项目面试复盘",
        "company": "示例公司",
        "job_role": "后端开发工程师",
        "publish_time": "2026-05-26T12:00:00+00:00",
        "score": 0.9123,
        "tags": ["后端", "python", "redis"],
        "matched_weakness_dimensions": ["project_experience"],
        "reason": "覆盖短板维度且岗位匹配度高",
        "ai_summary": "重点关注项目深挖与性能指标表达。",
        "high_frequency_questions": ["如何定位性能瓶颈？"],
        "score_breakdown": {
            "role": 0.9,
            "weakness": 0.8,
            "skill": 0.7,
            "quality": 0.9,
            "recency": 1.0,
        },
    }


class InterviewExpRecommendEndpointTest(unittest.TestCase):
    def tearDown(self) -> None:
        gateway_main._INTERVIEW_EXP_PIPELINE_MODULE = None
        gateway_main._INTERVIEW_EXP_PIPELINE_LOAD_ERROR = None

    def test_recommend_interview_exp_success_and_hide_debug_fields(self) -> None:
        recommender = _FakeRecommenderModule(
            items=[_build_recommendation_item("exp_a")],
            stats={"candidate_count": 1, "returned_count": 1, "requested_top_n": 5, "used_fallback": 0},
        )
        with patch.object(gateway_main, "get_db_connection", return_value=_DummyConnection()), patch.object(
            gateway_main,
            "_load_jobseeker_recommendation_context",
            return_value={"desired_job_title": None, "resume_target_role": None, "resume_skills": []},
        ), patch.object(gateway_main, "_load_interview_exp_pipeline_module", return_value=recommender):
            response = gateway_main.recommend_interview_exp(
                payload=InterviewExpRecommendRequest(
                    target_job_title="后端开发工程师",
                    weakness_dimensions=["project_experience"],
                    top_n=5,
                    include_debug=False,
                ),
                current_user={"user_id": 1001, "role_type": "job_seeker"},
            )

        self.assertEqual(response.target_job_title, "后端开发工程师")
        self.assertEqual(response.stats.returned_count, 1)
        self.assertEqual(len(response.items), 1)
        self.assertIsNone(response.items[0].score_breakdown)

    def test_recommend_interview_exp_should_keep_debug_fields_when_enabled(self) -> None:
        recommender = _FakeRecommenderModule(
            items=[_build_recommendation_item("exp_b")],
            stats={"candidate_count": 1, "returned_count": 1, "requested_top_n": 3, "used_fallback": 0},
        )
        with patch.object(gateway_main, "get_db_connection", return_value=_DummyConnection()), patch.object(
            gateway_main,
            "_load_jobseeker_recommendation_context",
            return_value={"desired_job_title": None, "resume_target_role": None, "resume_skills": []},
        ), patch.object(gateway_main, "_load_interview_exp_pipeline_module", return_value=recommender):
            response = gateway_main.recommend_interview_exp(
                payload=InterviewExpRecommendRequest(
                    target_job_title="后端开发工程师",
                    top_n=3,
                    include_debug=True,
                ),
                current_user={"user_id": 1001, "role_type": "job_seeker"},
            )

        self.assertEqual(response.stats.requested_top_n, 3)
        self.assertIsNotNone(response.items[0].score_breakdown)
        self.assertIn("role", response.items[0].score_breakdown or {})

    def test_recommend_interview_exp_should_reject_non_jobseeker_role(self) -> None:
        with self.assertRaises(HTTPException) as context:
            gateway_main.recommend_interview_exp(
                payload=InterviewExpRecommendRequest(target_job_title="后端开发工程师"),
                current_user={"user_id": 2001, "role_type": "hr"},
            )
        self.assertEqual(context.exception.status_code, 403)

    def test_recommend_interview_exp_should_raise_400_when_target_job_missing(self) -> None:
        with patch.object(gateway_main, "get_db_connection", return_value=_DummyConnection()), patch.object(
            gateway_main,
            "_load_jobseeker_recommendation_context",
            return_value={"desired_job_title": None, "resume_target_role": None, "resume_skills": []},
        ):
            with self.assertRaises(HTTPException) as context:
                gateway_main.recommend_interview_exp(
                    payload=InterviewExpRecommendRequest(target_job_title=""),
                    current_user={"user_id": 1002, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 400)

    def test_recommend_interview_exp_should_raise_503_when_recommender_unavailable(self) -> None:
        with patch.object(gateway_main, "get_db_connection", return_value=_DummyConnection()), patch.object(
            gateway_main,
            "_load_jobseeker_recommendation_context",
            return_value={"desired_job_title": "后端开发工程师", "resume_target_role": None, "resume_skills": []},
        ), patch.object(gateway_main, "_load_interview_exp_pipeline_module", return_value=None):
            gateway_main._INTERVIEW_EXP_PIPELINE_LOAD_ERROR = "mock missing module"
            with self.assertRaises(HTTPException) as context:
                gateway_main.recommend_interview_exp(
                    payload=InterviewExpRecommendRequest(target_job_title=""),
                    current_user={"user_id": 1003, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 503)
        self.assertIn("mock missing module", str(context.exception.detail))

    def test_recommend_interview_exp_should_raise_500_when_response_contract_invalid(self) -> None:
        invalid_item = _build_recommendation_item("exp_invalid")
        invalid_item["matched_weakness_dimensions"] = ["not_in_contract_enum"]
        recommender = _FakeRecommenderModule(
            items=[invalid_item],
            stats={"candidate_count": 1, "returned_count": 1, "requested_top_n": 1, "used_fallback": 0},
        )
        with patch.object(gateway_main, "get_db_connection", return_value=_DummyConnection()), patch.object(
            gateway_main,
            "_load_jobseeker_recommendation_context",
            return_value={"desired_job_title": None, "resume_target_role": None, "resume_skills": []},
        ), patch.object(gateway_main, "_load_interview_exp_pipeline_module", return_value=recommender):
            with self.assertRaises(HTTPException) as context:
                gateway_main.recommend_interview_exp(
                    payload=InterviewExpRecommendRequest(target_job_title="后端开发工程师"),
                    current_user={"user_id": 1004, "role_type": "job_seeker"},
                )
        self.assertEqual(context.exception.status_code, 500)
        self.assertIn("输出不符合契约", str(context.exception.detail))


if __name__ == "__main__":
    unittest.main()

