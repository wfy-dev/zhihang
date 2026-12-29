import sys
from pathlib import Path
import unittest
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from algorithms.agents.common.ability_dimensions import canonicalize_dimension, normalize_dimension_scores
from algorithms.agents.orchestrator.graph import run_orchestrator
def _build_external_interview_session(*, user_id: str, target_job_title: str, request_id: str) -> dict:
    _ = request_id
    return {
        'session_id': 'sess_ext_001',
        'user_id': user_id,
        'target_job_title': target_job_title,
        'interview_mode': 'text',
        'difficulty': 'medium',
        'started_at': '2026-05-26T00:00:00+00:00',
        'ended_at': '2026-05-26T00:20:00+00:00',
        'question_records': [
            {
                'question_id': 'q_ext_001',
                'phase': 'self_intro',
                'question': '请简述你的后端项目经验。',
                'answer': '我负责过缓存与接口性能优化。',
                'score': 82,
                'feedback': '项目细节较充分。',
                'asked_at': '2026-05-26T00:01:00+00:00',
                'answered_at': '2026-05-26T00:02:00+00:00',
            }
        ],
        'overall_score': 82,
        'dimension_scores': {
            'professional_skill': 84,
            'project_experience': 80,
            'communication': 78,
            'learning_ability': 85,
            'pressure_resistance': 79,
        },
    }


def _build_external_diagnosis_report(
    *,
    interview_session: dict,
    user_id: str,
    target_job_title: str,
    request_id: str,
) -> dict:
    _ = target_job_title, request_id
    return {
        'report_id': 'diag_ext_001',
        'session_id': str(interview_session.get('session_id') or 'sess_ext_001'),
        'user_id': user_id,
        'generated_at': '2026-05-26T00:25:00+00:00',
        'overall_score': 82,
        'dimension_scores': {
            'professional_skill': 84,
            'project_experience': 80,
            'communication': 78,
            'learning_ability': 85,
            'pressure_resistance': 79,
        },
        'top_gap_dimensions': ['communication'],
        'improvement_suggestions': [
            {
                'dimension': 'communication',
                'title': '强化结构化表达',
                'action_items': ['使用 STAR 模板重写 2 个项目故事。'],
            }
        ],
    }


def _build_external_learning_path(
    *,
    diagnosis_report: dict,
    user_id: str,
    target_job_title: str,
    request_id: str,
) -> dict:
    _ = diagnosis_report, request_id
    return {
        'plan_id': 'plan_ext_001',
        'user_id': user_id,
        'target_job_title': target_job_title,
        'generated_at': '2026-05-26T00:30:00+00:00',
        'total_weeks': 2,
        'estimated_total_hours': 10,
        'weeks': [
            {
                'week': 1,
                'theme': '表达与复盘',
                'milestone': '完成 1 套项目 STAR 稿',
                'tasks': [
                    {
                        'task_id': 'task_ext_001',
                        'title': '撰写项目 STAR 版本',
                        'resource_type': 'practice',
                        'estimated_hours': 3,
                    }
                ],
            }
        ],
    }


class OrchestratorSmokeTest(unittest.TestCase):
    def test_dimension_alias_can_be_normalized(self) -> None:
        self.assertEqual(canonicalize_dimension('pressure_resilience'), 'pressure_resistance')
        normalized = normalize_dimension_scores({'pressure_resilience': 72}, fill_missing=True)
        self.assertEqual(normalized['pressure_resistance'], 72.0)

    def test_orchestrator_graph_returns_structured_result(self) -> None:
        result = run_orchestrator(
            {
                'user_id': '1001',
                'target_job_title': '后端开发工程师',
                'request_id': 'test_req_001',
            }
        )
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['request_id'], 'test_req_001')
        self.assertIn('interview_session', result)
        self.assertIn('diagnosis_report', result)
        self.assertIn('learning_path', result)
        self.assertIn('observability', result)
        observability = result['observability']
        self.assertIsNone(observability.get('failed_node'))
        self.assertIn('interviewer', observability.get('node_timings_ms', {}))
        self.assertIn('diagnosis', observability.get('node_timings_ms', {}))
        self.assertIn('planner', observability.get('node_timings_ms', {}))
        self.assertGreaterEqual(len(observability.get('retry_logs', [])), 3)

    def test_orchestrator_graph_records_failed_node_and_retry_logs(self) -> None:
        with patch(
            'algorithms.agents.orchestrator.nodes.validate_with_schema',
            side_effect=ValueError('schema exploded'),
        ):
            result = run_orchestrator(
                {
                    'user_id': '1001',
                    'target_job_title': '后端开发工程师',
                    'request_id': 'test_req_failed_001',
                }
            )

        self.assertEqual(result['status'], 'failed')
        self.assertIsNone(result['interview_session'])
        self.assertIsNone(result['diagnosis_report'])
        self.assertIsNone(result['learning_path'])
        self.assertTrue(result['errors'])
        observability = result['observability']
        self.assertEqual(observability.get('failed_node'), 'interviewer')
        interviewer_logs = [item for item in observability.get('retry_logs', []) if item.get('node') == 'interviewer']
        self.assertEqual(len(interviewer_logs), 2)
        self.assertEqual(interviewer_logs[0].get('status'), 'retrying')
        self.assertEqual(interviewer_logs[-1].get('status'), 'failed')

    def test_orchestrator_graph_prefers_external_services_when_available(self) -> None:
        def fake_loader(module_name: str, symbol_name: str):
            mapping = {
                ('algorithms.agents.interviewer.service', 'build_interview_session'): _build_external_interview_session,
                ('algorithms.agents.diagnosis.service', 'build_diagnosis_report'): _build_external_diagnosis_report,
                ('algorithms.agents.planner.service', 'build_learning_path'): _build_external_learning_path,
            }
            return mapping.get((module_name, symbol_name))

        with patch('algorithms.agents.orchestrator.nodes._load_external_builder', side_effect=fake_loader):
            result = run_orchestrator(
                {
                    'user_id': '1001',
                    'target_job_title': '后端开发工程师',
                    'request_id': 'test_req_external_001',
                }
            )

        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['interview_session']['session_id'], 'sess_ext_001')
        self.assertEqual(result['diagnosis_report']['report_id'], 'diag_ext_001')
        self.assertEqual(result['learning_path']['plan_id'], 'plan_ext_001')


if __name__ == '__main__':
    unittest.main()

