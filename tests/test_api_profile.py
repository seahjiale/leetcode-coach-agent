import unittest

from fastapi.testclient import TestClient

from app.main import app


class ProfileApiTests(unittest.TestCase):
    def test_profile_endpoint_returns_learning_profile(self):
        client = TestClient(app)

        response = client.get('/profile')

        self.assertEqual(response.status_code, 200)
        self.assertIn('skill_scores', response.json())
        self.assertIn('solved_problems', response.json())


if __name__ == '__main__':
    unittest.main()
