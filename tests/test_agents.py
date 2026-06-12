import json
import os
import tempfile
import unittest

from app import agents
from app.agents import analyze_problem, recommend_next_problems, update_learning_profile
from app.prompts import build_messages


class AgentMvpTests(unittest.TestCase):
    def setUp(self):
        self._old_profile_file = agents.PROFILE_FILE
        self.tempdir = tempfile.TemporaryDirectory()
        agents.PROFILE_FILE = os.path.join(self.tempdir.name, "profiles.json")

    def tearDown(self):
        agents.PROFILE_FILE = self._old_profile_file
        self.tempdir.cleanup()
    def test_analyze_problem_classifies_topics_and_difficulty(self):
        analysis = analyze_problem("Two Sum: Given an array of integers, return indices of two numbers that add up to target.")

        self.assertIn("Arrays", analysis["categories"])
        self.assertIn("Hash Maps", analysis["categories"])
        self.assertEqual("Easy", analysis["difficulty"])
        self.assertTrue(analysis["learning_objectives"])
        self.assertTrue(analysis["common_mistakes"])

    def test_recommend_next_problems_prioritizes_weak_topics(self):
        profile = {
            "skill_scores": {
                "Arrays": 55,
                "Hash Maps": 42,
                "Sliding Window": 30,
            },
            "solved_problems": ["Two Sum"],
            "attempted_problems": [],
            "failed_problems": [],
            "recent_activity": [],
        }

        recommendations = recommend_next_problems(profile)

        self.assertTrue(recommendations)
        self.assertIn("Sliding Window", recommendations[0]["topic"])
        self.assertNotIn("Two Sum", [item["title"] for item in recommendations])

    def test_update_learning_profile_tracks_mastery_and_mistakes(self):
        profile = {
            "skill_scores": {"Arrays": 60, "Hash Maps": 50},
            "solved_problems": [],
            "attempted_problems": [],
            "failed_problems": [],
            "topics_practiced": [],
            "topics_mastered": [],
            "recent_activity": [],
            "common_mistakes": [],
        }

        updated = update_learning_profile(
            profile,
            problem_title="Two Sum",
            categories=["Arrays", "Hash Maps"],
            difficulty="Easy",
            outcome="solved",
            mistake="forgot to handle duplicates",
        )

        self.assertIn("Two Sum", updated["solved_problems"])
        self.assertIn("Arrays", updated["topics_practiced"])
        self.assertIn("forgot to handle duplicates", updated["common_mistakes"])

    def test_profile_memory_is_user_specific(self):
        agents.save_profile({"user_id": "alice", "solved_problems": ["Two Sum"]}, user_id="alice")
        agents.save_profile({"user_id": "bob", "solved_problems": ["Longest Substring"]}, user_id="bob")

        alice_profile = agents.load_profile("alice")
        bob_profile = agents.load_profile("bob")

        self.assertIn("Two Sum", alice_profile["solved_problems"])
        self.assertIn("Longest Substring", bob_profile["solved_problems"])
        self.assertNotEqual(alice_profile["solved_problems"], bob_profile["solved_problems"])

    def test_recommendations_avoid_recently_completed_problems(self):
        profile = {
            "skill_scores": {"Sliding Window": 35, "Arrays": 60, "Hash Maps": 50},
            "solved_problems": ["Practice Sliding Window problem"],
            "attempted_problems": [],
            "failed_problems": [],
            "recent_activity": [],
        }

        recommendations = recommend_next_problems(profile)

        self.assertTrue(recommendations)
        self.assertNotIn("Practice Sliding Window problem", [item["title"] for item in recommendations])

    def test_build_messages_includes_adaptive_coaching_context(self):
        messages = build_messages(
            problem="Two Sum",
            user_code="def two_sum(nums, target):",
            hint_level=2,
            question="I am stuck.",
            analysis_context="Difficulty: Easy; Categories: Arrays, Hash Maps",
            profile_context="Weak topics: Sliding Window; Mastery: Arrays 42%",
            retrieved_context="",
        )

        content = messages[1]['content']

        self.assertIn('ADAPTIVE COACHING CONTEXT', content)
        self.assertIn('Sliding Window', content)
        self.assertIn('Arrays, Hash Maps', content)


if __name__ == "__main__":
    unittest.main()
