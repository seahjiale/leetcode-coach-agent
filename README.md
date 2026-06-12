# AlgoMentor

An AI-powered DSA coaching MVP that combines Socratic hints, problem analysis, learning-profile memory, and practice recommendations.

## What it does
- Classifies the problem by topic and difficulty
- Provides progressive Socratic coaching hints
- Tracks learner skill progress and recent activity
- Suggests next practice areas based on weaker topics
- Serves a polished browser-based demo frontend

## Current MVP stack
- FastAPI backend for the coaching flow
- Azure / GitHub Models for AI responses
- Lightweight learning-profile memory for progress tracking
- Frontend dashboard for hints, analysis, and recommendations

## Project structure
- app/main.py — FastAPI backend and API routes
- app/agents.py — problem analysis, memory, and recommendation logic
- app/prompts.py — adaptive coaching prompt builder
- app/model_client.py — Azure/GitHub Models integration
- app/knowledge_base.py — optional retrieval grounding
- tests/ — regression tests for the agent and profile logic
- frontend/ — demo UI and dashboard

## Prerequisites
1. Python 3.11+
2. A GitHub Models token in your environment as GITHUB_TOKEN
3. Optional Azure Search variables for the knowledge-base feature

## Setup
1. Create and activate a virtual environment
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
3. Copy the example environment file and fill in your values
   ```bash
   copy .env.example .env
   ```
4. Start the backend
   ```bash
   uvicorn app.main:app --reload
   ```
5. Open the frontend from the project folder
   - Open frontend/index.html in your browser, or serve the folder with a simple static server.

## API
### GET /profile
Returns the current learner profile including mastery scores, solved/attempted history, and recent activity.

### POST /hint
Request body:
```json
{
  "problem": "Two Sum",
  "user_code": "def two_sum(nums, target):",
  "hint_level": 2,
  "question": "Can you explain the pattern?"
}
```

Response includes:
- hint_level
- hint
- analysis details
- recommendations
- updated profile snapshot

## Notes
- The knowledge-base retrieval is best-effort and will not block the app if it fails.
- The current implementation is an MVP for hackathon/demo use and uses lightweight local memory.
