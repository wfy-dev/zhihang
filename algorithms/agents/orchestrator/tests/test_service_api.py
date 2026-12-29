import sys
from pathlib import Path
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from algorithms.agents.orchestrator.service import app

_CLIENT = TestClient(app)


class OrchestratorServiceApiTest(unittest.TestCase):
    @patch('algorithms.agents.orchestrator.service.run_orchestrator')
    def test_invoke_should_strip_whitespace_and_call_runner(self, run_orchestrator_mock) -> None:
        run_orchestrator_mock.return_value = {'status': 'ok'}

        response = _CLIENT.post(
            '/invoke',
            json={
                'user_id': ' 1001 ',
                'target_job_title': ' 后端开发工程师 ',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ok'})
        run_orchestrator_mock.assert_called_once_with(
            {
                'user_id': '1001',
                'target_job_title': '后端开发工程师',
            }
        )

    @patch('algorithms.agents.orchestrator.service.run_orchestrator', side_effect=ValueError('bad payload'))
    def test_invoke_should_return_400_on_value_error(self, _run_orchestrator_mock) -> None:
        response = _CLIENT.post(
            '/invoke',
            json={
                'user_id': '1001',
                'target_job_title': '后端开发工程师',
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json().get('detail'), 'bad payload')

    @patch('algorithms.agents.orchestrator.service.run_orchestrator', side_effect=RuntimeError('boom'))
    def test_invoke_should_return_500_on_unexpected_error(self, _run_orchestrator_mock) -> None:
        response = _CLIENT.post(
            '/invoke',
            json={
                'user_id': '1001',
                'target_job_title': '后端开发工程师',
            },
        )

        self.assertEqual(response.status_code, 500)
        self.assertIn('orchestrator invoke failed: boom', response.json().get('detail', ''))


if __name__ == '__main__':
    unittest.main()

