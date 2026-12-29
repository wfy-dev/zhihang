import sys
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from algorithms.agents.orchestrator.state import build_initial_state


class OrchestratorStateTest(unittest.TestCase):
    def test_build_initial_state_should_trim_and_keep_request_id(self) -> None:
        state = build_initial_state(
            {
                'user_id': ' 1001 ',
                'target_job_title': ' 后端开发工程师 ',
                'request_id': ' req_custom_001 ',
            }
        )
        self.assertEqual(state['user_id'], '1001')
        self.assertEqual(state['target_job_title'], '后端开发工程师')
        self.assertEqual(state['request_id'], 'req_custom_001')

    def test_build_initial_state_should_generate_request_id_when_blank(self) -> None:
        state = build_initial_state(
            {
                'user_id': '1001',
                'target_job_title': '后端开发工程师',
                'request_id': '   ',
            }
        )
        self.assertTrue(state['request_id'].startswith('req_'))
        self.assertGreater(len(state['request_id']), 8)

    def test_build_initial_state_should_raise_on_blank_required_fields(self) -> None:
        with self.assertRaises(ValueError):
            build_initial_state({'user_id': '   ', 'target_job_title': '后端开发工程师'})
        with self.assertRaises(ValueError):
            build_initial_state({'user_id': '1001', 'target_job_title': '   '})

    def test_build_initial_state_should_raise_when_request_id_too_long(self) -> None:
        with self.assertRaises(ValueError):
            build_initial_state(
                {
                    'user_id': '1001',
                    'target_job_title': '后端开发工程师',
                    'request_id': 'r' * 65,
                }
            )

    def test_build_initial_state_should_raise_when_target_job_title_too_long(self) -> None:
        with self.assertRaises(ValueError):
            build_initial_state(
                {
                    'user_id': '1001',
                    'target_job_title': '后' * 101,
                }
            )

    def test_build_initial_state_should_raise_on_non_dict_payload(self) -> None:
        with self.assertRaises(ValueError):
            build_initial_state(None)  # type: ignore[arg-type]


if __name__ == '__main__':
    unittest.main()

