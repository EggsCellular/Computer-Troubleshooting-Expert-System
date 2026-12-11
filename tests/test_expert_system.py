import unittest

from expert_system_server import InferenceEngine, KNOWLEDGE_BASE, app


class InferenceEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = InferenceEngine(KNOWLEDGE_BASE)

    def test_selects_highest_priority_matching_rule(self):
        result = self.engine.diagnose(
            '1',
            {'slow': 'yes', 'task_manager': 'yes', 'usage': 'yes'},
        )
        self.assertEqual(result['rule_id'], 'P1')

    def test_diagnoses_each_problem_category(self):
        cases = [
            ('1', {'slow': 'no'}, 'P4'),
            ('2', {'power': 'yes', 'plugged': 'no'}, 'PW4'),
            ('3', {'wifi': 'no'}, 'I4'),
            ('4', {'freeze': 'yes', 'usage': 'no'}, 'F2'),
            ('5', {'power_on': 'yes', 'image': 'no', 'monitor': 'no'}, 'D1'),
        ]
        for problem_id, answers, expected_rule in cases:
            with self.subTest(problem_id=problem_id):
                result = self.engine.diagnose(problem_id, answers)
                self.assertEqual(result['rule_id'], expected_rule)

    def test_working_facts_are_isolated_between_diagnoses(self):
        first = self.engine.diagnose('1', {'slow': 'no'})
        second = self.engine.diagnose('1', {'slow': 'yes', 'task_manager': 'no'})
        self.assertEqual(first['rule_id'], 'P4')
        self.assertEqual(second['rule_id'], 'P3')


class DiagnosisApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_homepage_and_assets_are_served(self):
        page = self.client.get('/')
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'Computer Troubleshooting Expert System', page.data)
        assets = [
            self.client.get('/static/app.js'),
            self.client.get('/static/style.css'),
        ]
        try:
            for response in assets:
                self.assertEqual(response.status_code, 200)
        finally:
            for response in assets:
                response.close()

    def test_returns_diagnosis_for_valid_request(self):
        response = self.client.post(
            '/api/diagnose',
            json={
                'problemId': '3',
                'answers': {'wifi': 'yes', 'internet': 'no', 'router': 'no'},
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()['conclusion'],
            'Internet problem is external to the computer.',
        )

    def test_rejects_malformed_answers(self):
        invalid_requests = [
            {'problemId': '1', 'answers': []},
            {'problemId': '1', 'answers': {'slow': 'sometimes'}},
            {'problemId': '1', 'answers': {'wifi': 'yes'}},
            {'problemId': ['1'], 'answers': {}},
            {'problemId': '1', 'answers': {'slow': []}},
        ]
        for payload in invalid_requests:
            with self.subTest(payload=payload):
                response = self.client.post('/api/diagnose', json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn('error', response.get_json())

    def test_rejects_non_json_request_body(self):
        response = self.client.post('/api/diagnose', data='not json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())


if __name__ == '__main__':
    unittest.main()
