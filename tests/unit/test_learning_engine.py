import unittest

from algorithms.recommendation.learning import build_learning_recommendation


class LearningEngineTest(unittest.TestCase):
    def test_build_learning_recommendation(self):
        result = build_learning_recommendation(
            user_profile={
                "user_id": 1,
                "available_hours_per_week": 8,
                "target_weeks": 4,
                "ability_scores": {
                    "professional_skill": 62,
                    "project_experience": 50,
                    "communication": 70,
                    "learning_ability": 75,
                    "pressure_resilience": 68,
                },
                "skills": [{"id": 1, "name": "Python"}, {"id": 5, "name": "SQL"}],
            },
            job_requirement={
                "job_id": 1,
                "ability_scores": {
                    "professional_skill": 85,
                    "project_experience": 80,
                    "communication": 70,
                    "learning_ability": 75,
                    "pressure_resilience": 75,
                },
                "required_skills": [
                    {"id": 1, "name": "Python", "importance": 5},
                    {"id": 5, "name": "SQL", "importance": 5},
                    {"id": 7, "name": "Redis", "importance": 5},
                ],
            },
            learning_resources=[
                {
                    "id": 1,
                    "title": "Redis 入门与实战",
                    "type": "course",
                    "url": "https://example.com/redis",
                    "target_ability": "professional_skill",
                    "estimated_hours": 5,
                    "difficulty": "basic",
                    "skills": [{"id": 7, "name": "Redis", "weight": 1}],
                }
            ],
        )

        self.assertEqual(result["gap_analysis"]["top_gap_dimension"], "project_experience")
        self.assertEqual(result["recommended_resources"][0]["title"], "Redis 入门与实战")
        self.assertIn("score_detail", result["recommended_resources"][0])
        self.assertIn("knowledge_base_summary", result)
        self.assertIn("recommendation_meta", result)
        self.assertGreaterEqual(len(result["weekly_plan"]), 1)


if __name__ == "__main__":
    unittest.main()
