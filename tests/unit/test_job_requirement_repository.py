import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "apps" / "api-gateway"))

from app.job_requirement_repository import build_skill_tree, infer_job_ability_expectations


class JobRequirementRepositoryTest(unittest.TestCase):
    def test_infer_job_ability_expectations(self):
        scores, confidence = infer_job_ability_expectations(
            {
                "title": "大数据开发工程师",
                "category": "数据开发",
                "description": "负责离线数据开发、数仓建模和 Spark 任务优化",
                "requirements": "Java SQL Spark Linux 高并发 线上稳定性",
            },
            [
                {"skill_name": "Java", "is_must": True},
                {"skill_name": "SQL", "is_must": True},
                {"skill_name": "Spark", "is_must": True},
                {"skill_name": "Linux", "is_must": False},
            ],
        )

        self.assertGreaterEqual(scores["professional_skill"], 85)
        self.assertGreaterEqual(scores["pressure_resilience"], 78)
        self.assertGreaterEqual(confidence, 0.8)

    def test_build_skill_tree(self):
        tree = build_skill_tree(
            [
                {
                    "skill_id": 1,
                    "skill_name": "Python",
                    "category": "programming",
                    "is_must": True,
                    "importance": 5,
                },
                {
                    "skill_id": 2,
                    "skill_name": "Redis",
                    "category": "database",
                    "is_must": False,
                    "importance": 3,
                },
            ]
        )

        self.assertEqual([node["category"] for node in tree], ["database", "programming"])
        self.assertEqual(tree[1]["skills"][0]["skill_name"], "Python")


if __name__ == "__main__":
    unittest.main()
