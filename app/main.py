from pathlib import Path

from dotenv import load_dotenv
load_dotenv()  # load .env before anything else reads os.environ

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.prompts import build_messages
from app.model_client import chat_completion
from app.knowledge_base import retrieve_context
from app.agents import analyze_problem, load_profile, orchestrate_session, recommend_next_problems, save_profile, update_learning_profile

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(title="LeetCode Coach Agent")

# Allow a local frontend / browser-based demo to call this freely
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class HintRequest(BaseModel):
    problem: str = Field(..., description="The LeetCode problem title + description")
    user_code: str = Field("", description="The student's current code/attempt, if any")
    hint_level: int = Field(..., ge=1, le=4, description="Hint level 1-4")
    question: str = Field("", description="Optional free-text question from the student")


class HintResponse(BaseModel):
    hint_level: int
    hint: str
    analysis: dict | None = None
    recommendations: list[dict] | None = None
    profile: dict | None = None


@app.get("/")
def root():
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/ui", StaticFiles(directory=FRONTEND_DIR), name="ui")


@app.get("/profile")
def get_profile():
    profile = load_profile()
    return profile


@app.post("/hint", response_model=HintResponse)
def get_hint(req: HintRequest):
    try:
        orchestration = orchestrate_session(req.problem, req.user_code, req.hint_level, req.question)
        analysis = orchestration["analysis"]

        profile = load_profile()
        updated_profile = update_learning_profile(
            profile,
            problem_title=req.problem.splitlines()[0] or "Custom problem",
            categories=analysis["categories"],
            difficulty=analysis["difficulty"],
            outcome="attempted",
            mistake=None,
        )
        save_profile(updated_profile)

        retrieved = retrieve_context(req.problem)

        analysis_context = (
            f"Difficulty: {analysis['difficulty']}; "
            f"Categories: {', '.join(analysis['categories'])}; "
            f"Prerequisites: {', '.join(analysis['prerequisite_concepts'])}"
        )
        profile_context = (
            f"Weakest topics: {', '.join(sorted(updated_profile['skill_scores'], key=lambda x: updated_profile['skill_scores'][x])[:4])}; "
            f"Solved problems: {len(updated_profile['solved_problems'])}; "
            f"Mistakes: {', '.join(updated_profile['common_mistakes'][-3:]) if updated_profile['common_mistakes'] else 'none yet'}"
        )

        messages = build_messages(
            problem=req.problem,
            user_code=req.user_code,
            hint_level=req.hint_level,
            question=req.question,
            analysis_context=analysis_context,
            profile_context=profile_context,
            retrieved_context=retrieved,
        )
        hint_text = chat_completion(messages)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Model call failed: {e}")

    return HintResponse(
        hint_level=req.hint_level,
        hint=hint_text,
        analysis=analysis,
        recommendations=orchestration["recommendations"],
        profile=updated_profile,
    )
