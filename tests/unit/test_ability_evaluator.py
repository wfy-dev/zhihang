import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "apps" / "api-gateway"))

from app.ability_evaluator import ability_scores_to_radar_payload, evaluate_resume_profile
from app.models import EducationItem, ProjectItem, ResumeProfile


class AbilityEvaluatorTest(unittest.TestCase):
    def test_evaluate_resume_profile(self):
        profile = ResumeProfile(
            name="张三",
            phone="13800138000",
            email="zhangsan@example.com",
            city="杭州",
            target_role="后端开发工程师",
            target_salary="15k-25k",
            skills=["Python", "Redis", "Docker"],
            educations=[EducationItem(school="浙江大学", degree="本科", major="计算机科学与技术")],
            projects=[
                ProjectItem(
                    name="职航智能求职平台",
                    role="后端开发",
                    highlights="负责 Python FastAPI 接口开发，使用 Redis 优化性能并完成 Docker 部署上线。",
                )
            ],
            raw_text="技能：Python Redis Docker。项目：负责接口开发、性能优化、部署上线。",
        )

        result = evaluate_resume_profile(
            profile,
            user_id=7,
            skill_catalog=[
                {"skill_name": "Python", "category": "backend"},
                {"skill_name": "Redis", "category": "backend"},
                {"skill_name": "Docker", "category": "devops"},
            ],
        )

        self.assertEqual(result.user_id, 7)
        self.assertGreaterEqual(result.ability_scores.professional_skill, 70)
        self.assertGreaterEqual(result.ability_scores.project_experience, 65)
        self.assertGreaterEqual(len(result.skill_masteries), 3)
        self.assertEqual(result.skill_masteries[0].mastery_level, "熟练")

        radar_payload = ability_scores_to_radar_payload(result.ability_scores)
        self.assertIn("skill_score", radar_payload)
        self.assertIn("pressure_score", radar_payload)


if __name__ == "__main__":
    unittest.main()
