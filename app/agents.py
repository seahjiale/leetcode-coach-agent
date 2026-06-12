"""Lightweight agent helpers for the AlgoMentor MVP.

This module provides:
- problem analysis heuristics
- a simple learning-profile memory store
- recommendation rules for next practice problems
- a small orchestrator used by the API layer
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROFILE_FILE = BASE_DIR / "agent_memory.json"

TOPIC_KEYWORDS = {
    "Arrays": ["array", "arrays", "nums", "numbers", "subarray", "subarrays", "indices"],
    "Strings": ["string", "strings", "substring", "palindrome", "char", "character"],
    "Hash Maps": ["hash", "map", "dictionary", "frequency", "seen", "target", "pair"],
    "Linked Lists": ["linked list", "listnode", "next node", "head", "tail"],
    "Trees": ["tree", "node", "binary tree", "bst", "root", "leaf"],
    "Graphs": ["graph", "vertex", "edge", "bfs", "dfs", "cycle", "adjacency"],
    "Dynamic Programming": ["dp", "dynamic", "memo", "cache", "partition", "coin"],
    "Binary Search": ["binary search", "search space", "sorted", "mid", "lower bound"],
    "Sliding Window": ["window", "sliding", "substring", "max sum", "consecutive"],
    "Backtracking": ["backtrack", "dfs", "combinations", "permutations", "solve"],
    "Greedy": ["greedy", "minimum", "maximum", "choose", "local optimum"],
    "Heap/Priority Queue": ["heap", "priority queue", "kth", "top k", "min heap"],
}

DEFAULT_PROFILE = {
    "user_id": "default",
    "skill_scores": {
        "Arrays": 60,
        "Strings": 55,
        "Hash Maps": 50,
        "Linked Lists": 40,
        "Trees": 35,
        "Graphs": 30,
        "Dynamic Programming": 25,
        "Binary Search": 45,
        "Sliding Window": 35,
        "Backtracking": 30,
        "Greedy": 40,
        "Heap/Priority Queue": 35,
    },
    "solved_problems": [],
    "attempted_problems": [],
    "failed_problems": [],
    "topics_practiced": [],
    "topics_mastered": [],
    "recent_activity": [],
    "common_mistakes": [],
}


def _text_lower(text: str) -> str:
    return text.lower()


def infer_categories(problem_text: str) -> list[str]:
    lower = _text_lower(problem_text)
    matches = []
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(keyword in lower for keyword in keywords):
            matches.append(topic)
    if not matches:
        matches = ["Arrays"]
    return matches


def infer_difficulty(problem_text: str) -> str:
    lower = _text_lower(problem_text)
    if any(word in lower for word in ["hard", "serialize", "minimum path", "regex", "n-queen", "trie"]):
        return "Hard"
    if any(word in lower for word in ["easy", "simple", "two sum", "palindrome", "valid parentheses"]):
        return "Easy"
    return "Medium"


def build_prerequisites(categories: list[str]) -> list[str]:
    prerequisite_map = {
        "Arrays": ["indexing and iteration", "prefix sums", "two-pointer logic"],
        "Hash Maps": ["dictionary lookups", "frequency counting"],
        "Strings": ["character traversal", "substring reasoning"],
        "Sliding Window": ["two-pointer movement", "maintaining invariants"],
        "Dynamic Programming": ["recurrence relations", "memoization"],
        "Trees": ["DFS/BFS traversal", "recursion"],
        "Graphs": ["adjacency representation", "visited states"],
        "Binary Search": ["monotonicity", "midpoint reasoning"],
        "Greedy": ["local choice validation"],
        "Heap/Priority Queue": ["priority ordering", "heap operations"],
        "Linked Lists": ["pointer updates", "cycle detection"],
        "Backtracking": ["state space exploration", "constraint pruning"],
    }

    prereqs = []
    for category in categories:
        prereqs.extend(prerequisite_map.get(category, []))
    return list(dict.fromkeys(prereqs))[:4]


def build_learning_objectives(categories: list[str]) -> list[str]:
    objectives = {
        "Arrays": "Recognize when a linear scan or two-pointer pattern is the best fit.",
        "Hash Maps": "Use fast lookups to reduce nested-loop complexity.",
        "Strings": "Practice character-level reasoning and substring patterns.",
        "Sliding Window": "Maintain an efficient moving window and update invariants as you expand or shrink it.",
        "Dynamic Programming": "Break the problem into smaller overlapping states and reuse prior results.",
        "Binary Search": "Apply monotonic constraints to narrow the search range efficiently.",
        "Trees": "Reason through recursive and iterative traversal strategies.",
        "Graphs": "Track visited nodes and edge relationships in a connected structure.",
        "Greedy": "Choose locally optimal moves that still lead to a valid global solution.",
        "Heap/Priority Queue": "Use priority order to manage the next best item efficiently.",
        "Linked Lists": "Handle pointer movement carefully and identify cycle or merge patterns.",
        "Backtracking": "Explore candidate states and prune invalid branches early.",
    }

    return [objectives.get(category, f"Strengthen your understanding of {category} patterns.") for category in categories[:4]]


def build_common_mistakes(categories: list[str]) -> list[str]:
    mistakes = {
        "Arrays": ["Off-by-one loop errors", "Forgetting to update the current index correctly"],
        "Hash Maps": ["Using the wrong key or value", "Forgetting duplicate handling"],
        "Strings": ["Confusing index boundaries", "Ignoring empty-string cases"],
        "Sliding Window": ["Not shrinking the window when it becomes invalid", "Overlooking the invariant update"],
        "Dynamic Programming": ["Missing base cases", "Recomputing overlapping states"],
        "Binary Search": ["Using the wrong mid calculation", "Forgetting the search bounds update"],
    }
    result = []
    for category in categories:
        result.extend(mistakes.get(category, [f"Double-check your {category.lower()} assumptions."]))
    return list(dict.fromkeys(result))[:4]


def analyze_problem(problem_text: str) -> dict:
    categories = infer_categories(problem_text)
    difficulty = infer_difficulty(problem_text)
    return {
        "problem_summary": problem_text[:180],
        "categories": categories,
        "difficulty": difficulty,
        "prerequisite_concepts": build_prerequisites(categories),
        "learning_objectives": build_learning_objectives(categories),
        "common_mistakes": build_common_mistakes(categories),
    }


def _read_profile_store() -> dict:
    profile_path = Path(PROFILE_FILE)
    if not profile_path.exists():
        return {}

    try:
        data = json.loads(profile_path.read_text(encoding="utf-8"))
    except Exception:
        return {}

    if isinstance(data, dict) and "skill_scores" in data and "solved_problems" in data:
        return {data.get("user_id", "default"): data}

    return data if isinstance(data, dict) else {}


def load_profile(user_id: str = "default") -> dict:
    store = _read_profile_store()
    profile = store.get(user_id)

    if profile is None:
        profile = dict(DEFAULT_PROFILE)
        profile["user_id"] = user_id
        save_profile(profile, user_id)
        return profile

    return {**DEFAULT_PROFILE, **profile, "user_id": user_id}


def save_profile(profile: dict, user_id: str = "default") -> None:
    profile = {**DEFAULT_PROFILE, **profile, "user_id": user_id}
    profile_path = Path(PROFILE_FILE)
    profile_path.parent.mkdir(parents=True, exist_ok=True)

    store = _read_profile_store()
    store[user_id] = profile
    profile_path.write_text(json.dumps(store, indent=2), encoding="utf-8")


def update_learning_profile(profile: dict, problem_title: str, categories: list[str], difficulty: str, outcome: str = "attempted", mistake: str | None = None) -> dict:
    updated = dict(profile)

    if problem_title not in updated.get("attempted_problems", []) and outcome != "solved":
        updated.setdefault("attempted_problems", []).append(problem_title)

    if outcome == "solved" and problem_title not in updated.get("solved_problems", []):
        updated.setdefault("solved_problems", []).append(problem_title)
    elif outcome == "failed" and problem_title not in updated.get("failed_problems", []):
        updated.setdefault("failed_problems", []).append(problem_title)

    for category in categories:
        updated.setdefault("topics_practiced", [])
        if category not in updated["topics_practiced"]:
            updated["topics_practiced"].append(category)

    skill_scores = dict(updated.get("skill_scores", {}))
    for category in categories:
        current = skill_scores.get(category, 50)
        delta = 4 if outcome == "solved" else 1 if outcome == "attempted" else -2
        skill_scores[category] = max(0, min(100, current + delta))

    updated["skill_scores"] = skill_scores

    if outcome == "solved":
        mastered = [topic for topic, score in skill_scores.items() if score >= 80]
        updated["topics_mastered"] = list(dict.fromkeys(mastered))

    if mistake:
        mistakes = list(updated.get("common_mistakes", []))
        if mistake not in mistakes:
            mistakes.append(mistake)
        updated["common_mistakes"] = mistakes

    updated.setdefault("recent_activity", []).append({
        "title": problem_title,
        "difficulty": difficulty,
        "outcome": outcome,
        "timestamp": "recently",
    })
    updated["recent_activity"] = updated["recent_activity"][-5:]

    return updated


def recommend_next_problems(profile: dict) -> list[dict]:
    skill_scores = profile.get("skill_scores", {})
    solved = set(profile.get("solved_problems", []))

    ranked_topics = sorted(skill_scores.items(), key=lambda item: (item[1], item[0]))
    weak_topics = [topic for topic, _ in ranked_topics if topic not in solved]

    suggestions = []
    for topic in weak_topics[:3]:
        title = f"Practice {topic} problem"
        if title in solved:
            continue

        difficulty = "Easy" if skill_scores[topic] < 45 else "Medium"
        suggestions.append({
            "title": title,
            "topic": topic,
            "difficulty": difficulty,
            "reason": f"This topic is currently at {skill_scores[topic]}% mastery and needs more reinforcement.",
        })

    if not suggestions:
        suggestions.append({
            "title": "Mixed pattern warm-up",
            "topic": "Arrays",
            "difficulty": "Easy",
            "reason": "No weak topic is currently flagged, so a light review is recommended.",
        })

    return suggestions[:3]


def orchestrate_session(problem_text: str, user_code: str, hint_level: int, question: str = "", user_id: str = "default") -> dict:
    analysis = analyze_problem(problem_text)
    profile = load_profile(user_id)
    recommendations = recommend_next_problems(profile)
    return {
        "analysis": analysis,
        "profile": profile,
        "recommendations": recommendations,
        "session_context": {
            "hint_level": hint_level,
            "question": question,
            "user_code_preview": user_code[:120],
        },
    }
