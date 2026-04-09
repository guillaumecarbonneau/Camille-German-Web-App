from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.schemas import (
    AddPointsRequest,
    ConfirmGoalsRequest,
    CreateRewardRequest,
    CreateSessionRequest,
    CueCardsResponse,
    ExtractGoalsResponse,
    MCQChildResponse,
    MCQParentResponse,
    QuizAttemptRequest,
    QuizAttemptResponse,
    RewardsResponse,
    StudySessionResponse,
    SummaryResponse,
    WrittenQuestionsResponse,
)
from app.services.content_generator import (
    generate_cue_cards,
    generate_goals,
    generate_mcq,
    generate_summaries,
    generate_written_questions,
)
from app.services.document_parser import SUPPORTED_EXTENSIONS, detect_language, extract_text_from_file
from app.services.store import SessionRecord, store

settings = get_settings()
app = FastAPI(title="School Helper API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _get_session(session_id: str) -> SessionRecord:
    session = store.sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/sessions", response_model=StudySessionResponse)
def create_session(payload: CreateSessionRequest) -> StudySessionResponse:
    session_id = uuid.uuid4().hex[:12]
    session = SessionRecord(
        session_id=session_id,
        title=payload.title,
        child_name=payload.child_name,
        child_age=payload.child_age,
        school_level=payload.school_level,
    )
    store.sessions[session_id] = session

    # Seed default rewards for convenience
    if not session.rewards:
        store.create_reward(session, "Choose dessert", 50)
        store.create_reward(session, "Movie night", 100)
        store.create_reward(session, "Extra screen time", 150)

    return StudySessionResponse(**session.__dict__)


@app.post("/api/sessions/{session_id}/upload")
async def upload_files(session_id: str, files: list[UploadFile] = File(...)) -> dict:
    session = _get_session(session_id)
    combined_text: list[str] = []

    for file in files:
        suffix = Path(file.filename).suffix.lower()
        if suffix not in SUPPORTED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")

        destination = UPLOAD_DIR / f"{uuid.uuid4().hex}_{file.filename}"
        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        extracted = extract_text_from_file(destination)
        session.files.append({"filename": file.filename, "path": str(destination)})
        combined_text.append(extracted)

    session.extracted_text = "\n\n".join(part for part in combined_text if part).strip()
    session.source_language = detect_language(session.extracted_text)

    return {
        "session_id": session_id,
        "uploaded_files": [f["filename"] for f in session.files],
        "source_language": session.source_language,
        "text_length": len(session.extracted_text),
    }


@app.post("/api/sessions/{session_id}/extract-goals", response_model=ExtractGoalsResponse)
def extract_goals(session_id: str) -> ExtractGoalsResponse:
    session = _get_session(session_id)
    if not session.extracted_text:
        raise HTTPException(status_code=400, detail="No extracted text available. Upload files first.")

    session.goals = generate_goals(session.extracted_text, session.child_age, session.school_level)
    return ExtractGoalsResponse(
        source_language=session.source_language,
        raw_excerpt=session.extracted_text[:700],
        proposed_learning_goals=session.goals,
    )


@app.put("/api/sessions/{session_id}/goals")
def confirm_goals(session_id: str, payload: ConfirmGoalsRequest) -> dict:
    session = _get_session(session_id)
    session.goals = payload.goals
    return {"session_id": session_id, "goals": session.goals}


@app.post("/api/sessions/{session_id}/generate-summary", response_model=SummaryResponse)
def create_summary(session_id: str) -> SummaryResponse:
    session = _get_session(session_id)
    if not session.goals:
        raise HTTPException(status_code=400, detail="No confirmed learning goals available.")

    summaries = generate_summaries(session.goals)
    session.german_summary = summaries["de"]
    session.english_summary = summaries["en"]
    return SummaryResponse(german_summary=session.german_summary, english_summary=session.english_summary)


@app.post("/api/sessions/{session_id}/generate-cue-cards", response_model=CueCardsResponse)
def create_cue_cards(session_id: str) -> CueCardsResponse:
    session = _get_session(session_id)
    if not session.goals:
        raise HTTPException(status_code=400, detail="No confirmed learning goals available.")

    session.cue_cards = generate_cue_cards(session.goals)
    return CueCardsResponse(cue_cards=session.cue_cards)


@app.post("/api/sessions/{session_id}/generate-written-questions", response_model=WrittenQuestionsResponse)
def create_written_questions(session_id: str) -> WrittenQuestionsResponse:
    session = _get_session(session_id)
    if not session.goals:
        raise HTTPException(status_code=400, detail="No confirmed learning goals available.")

    session.written_questions = generate_written_questions(session.goals)
    return WrittenQuestionsResponse(questions=session.written_questions)


@app.post("/api/sessions/{session_id}/generate-mcq", response_model=MCQParentResponse)
def create_mcq(session_id: str) -> MCQParentResponse:
    session = _get_session(session_id)
    if not session.goals:
        raise HTTPException(status_code=400, detail="No confirmed learning goals available.")

    session.mcq_parent = generate_mcq(session.goals)
    return MCQParentResponse(questions=session.mcq_parent)


@app.get("/api/parent/sessions/{session_id}/answers", response_model=MCQParentResponse)
def get_parent_answers(session_id: str) -> MCQParentResponse:
    session = _get_session(session_id)
    return MCQParentResponse(questions=session.mcq_parent)


@app.get("/api/sessions/{session_id}/study")
def get_child_study_view(session_id: str) -> dict:
    session = _get_session(session_id)
    child_safe_questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in session.mcq_parent
    ]
    return {
        "session_id": session_id,
        "title": session.title,
        "child_name": session.child_name,
        "cue_cards": session.cue_cards,
        "questions": child_safe_questions,
        "total_points": session.total_points,
    }


@app.post("/api/sessions/{session_id}/quiz-attempt", response_model=QuizAttemptResponse)
def submit_quiz_attempt(session_id: str, payload: QuizAttemptRequest) -> QuizAttemptResponse:
    session = _get_session(session_id)
    if not session.mcq_parent:
        raise HTTPException(status_code=400, detail="No MCQ quiz available.")

    total = len(session.mcq_parent)
    correct = 0
    for answer, question in zip(payload.answers, session.mcq_parent):
        if answer == question["correct_option_index"]:
            correct += 1

    score_percent = int((correct / max(total, 1)) * 100)
    points_awarded = 5
    if score_percent >= 80:
        points_awarded += 10
    session.total_points += points_awarded

    return QuizAttemptResponse(
        score_percent=score_percent,
        correct_count=correct,
        total_questions=total,
        points_awarded=points_awarded,
    )


@app.get("/api/children/{session_id}/rewards", response_model=RewardsResponse)
def get_rewards(session_id: str) -> RewardsResponse:
    session = _get_session(session_id)
    return RewardsResponse(total_points=session.total_points, rewards=session.rewards)


@app.post("/api/children/{session_id}/points")
def add_points(session_id: str, payload: AddPointsRequest) -> dict:
    session = _get_session(session_id)
    session.total_points += payload.points
    return {"session_id": session_id, "total_points": session.total_points, "reason": payload.reason}


@app.post("/api/sessions/{session_id}/rewards")
def create_reward(session_id: str, payload: CreateRewardRequest) -> dict:
    session = _get_session(session_id)
    reward = store.create_reward(session, payload.title, payload.points_required)
    return {"reward": reward}


@app.post("/api/sessions/{session_id}/rewards/{reward_id}/claim")
def claim_reward(session_id: str, reward_id: int) -> dict:
    session = _get_session(session_id)
    reward = next((reward for reward in session.rewards if reward.id == reward_id), None)
    if not reward:
        raise HTTPException(status_code=404, detail="Reward not found")
    reward.claimed = True
    return {"reward": reward}
