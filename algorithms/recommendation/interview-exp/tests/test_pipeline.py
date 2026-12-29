import sys
from datetime import datetime, timezone
from pathlib import Path
import unittest

MODULE_ROOT = Path(__file__).resolve().parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from pipeline import recommend_interview_experiences


def _fixed_time() -> str:
    return datetime(2026, 5, 20, 12, 0, 0, tzinfo=timezone.utc).isoformat()


class InterviewExpPipelineTest(unittest.TestCase):
    def test_rank_prefers_matching_role_and_weakness(self) -> None:
        experiences = [
            {
                "exp_id": "exp_a",
                "title": "后端项目深挖实战",
                "company": "A 公司",
                "job_role": "后端开发工程师",
                "tags": ["后端", "python", "redis"],
                "covered_dimensions": ["project_experience"],
                "publish_time": _fixed_time(),
                "like_count": 120,
                "collect_count": 80,
                "ai_summary": "A",
                "high_frequency_questions": ["Q1"],
            },
            {
                "exp_id": "exp_b",
                "title": "产品沟通面试技巧",
                "company": "B 公司",
                "job_role": "产品经理",
                "tags": ["产品", "沟通"],
                "covered_dimensions": ["communication"],
                "publish_time": _fixed_time(),
                "like_count": 130,
                "collect_count": 90,
                "ai_summary": "B",
                "high_frequency_questions": ["Q2"],
            },
        ]

        items, _ = recommend_interview_experiences(
            user_id="u001",
            target_job_title="后端开发工程师",
            weakness_dimensions=["project_experience"],
            user_skills=["python", "redis"],
            top_n=2,
            experiences=experiences,
        )

        self.assertEqual(items[0]["exp_id"], "exp_a")
        self.assertIn("project_experience", items[0]["matched_weakness_dimensions"])

    def test_exclude_exp_ids_works(self) -> None:
        experiences = [
            {
                "exp_id": "exp_a",
                "title": "后端 A",
                "company": "A 公司",
                "job_role": "后端开发工程师",
                "tags": ["后端"],
                "covered_dimensions": ["professional_skill"],
                "publish_time": _fixed_time(),
                "like_count": 50,
                "collect_count": 50,
                "ai_summary": "A",
                "high_frequency_questions": ["Q1"],
            },
            {
                "exp_id": "exp_b",
                "title": "后端 B",
                "company": "B 公司",
                "job_role": "后端开发工程师",
                "tags": ["后端"],
                "covered_dimensions": ["professional_skill"],
                "publish_time": _fixed_time(),
                "like_count": 40,
                "collect_count": 40,
                "ai_summary": "B",
                "high_frequency_questions": ["Q2"],
            },
        ]

        items, stats = recommend_interview_experiences(
            user_id="u001",
            target_job_title="后端开发工程师",
            exclude_exp_ids=["exp_a"],
            top_n=5,
            experiences=experiences,
        )

        self.assertTrue(all(item["exp_id"] != "exp_a" for item in items))
        self.assertEqual(stats["exclude_count"], 1)

    def test_top_n_limit_and_score_breakdown(self) -> None:
        experiences = [
            {
                "exp_id": "exp_a",
                "title": "后端 A",
                "company": "A 公司",
                "job_role": "后端开发工程师",
                "tags": ["后端", "python"],
                "covered_dimensions": ["professional_skill"],
                "publish_time": _fixed_time(),
                "like_count": 90,
                "collect_count": 60,
                "ai_summary": "A",
                "high_frequency_questions": ["Q1"],
            },
            {
                "exp_id": "exp_b",
                "title": "后端 B",
                "company": "B 公司",
                "job_role": "后端开发工程师",
                "tags": ["后端", "java"],
                "covered_dimensions": ["professional_skill"],
                "publish_time": _fixed_time(),
                "like_count": 85,
                "collect_count": 55,
                "ai_summary": "B",
                "high_frequency_questions": ["Q2"],
            },
        ]

        items, stats = recommend_interview_experiences(
            user_id="u001",
            target_job_title="后端开发工程师",
            top_n=1,
            experiences=experiences,
        )

        self.assertEqual(len(items), 1)
        self.assertEqual(stats["requested_top_n"], 1)
        self.assertIn("score_breakdown", items[0])
        self.assertIn("role", items[0]["score_breakdown"])


if __name__ == "__main__":
    unittest.main()
