import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "apps" / "api-gateway"))

from app.learning_repository import (
    build_learning_resource_from_row,
    classify_resource_category,
    merge_user_skills,
    normalize_mastery_skills,
    normalize_question_skills,
)


class LearningRepositoryTest(unittest.TestCase):
    def test_classify_resource_category(self):
        self.assertEqual(classify_resource_category("course"), "micro_course_video")
        self.assertEqual(classify_resource_category("video"), "micro_course_video")
        self.assertEqual(classify_resource_category("interview"), "interview_experience")
        self.assertEqual(classify_resource_category("exercise"), "practice_question")
        self.assertEqual(classify_resource_category("project"), "hands_on_project")

    def test_build_learning_resource_from_row(self):
        resource = build_learning_resource_from_row(
            {
                "id": 1,
                "title": "FastAPI 微课",
                "type": "video",
                "url": "https://example.com/video",
                "tags": ["Python", "FastAPI", "professional_skill"],
                "difficulty": "beginner",
                "duration_minutes": 90,
            },
            [{"id": 1, "name": "Python", "category": "programming"}],
        )

        self.assertEqual(resource["resource_category"], "micro_course_video")
        self.assertEqual(resource["estimated_hours"], 1.5)
        self.assertEqual(resource["skills"][0]["name"], "Python")

    def test_normalize_question_skills(self):
        skills = normalize_question_skills(
            [{"id": 7, "name": "Redis", "category": "backend", "weight": 1}]
        )

        self.assertEqual(skills[0]["id"], 7)
        self.assertEqual(skills[0]["weight"], 1.0)

    def test_merge_user_skills_prefers_mastery_rows(self):
        mastery_skills = normalize_mastery_skills(
            [{"id": 7, "name": "Redis", "category": "backend", "mastery_score": 82}]
        )
        merged = merge_user_skills(mastery_skills, [{"id": 1, "name": "Redis"}, {"id": 2, "name": "SQL"}])

        self.assertEqual([skill["name"] for skill in merged], ["Redis", "SQL"])
        self.assertEqual(merged[0]["mastery_score"], 82)


if __name__ == "__main__":
    unittest.main()
