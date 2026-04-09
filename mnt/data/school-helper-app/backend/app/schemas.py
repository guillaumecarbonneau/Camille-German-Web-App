from typing import Literal
from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    title: str
    child_name: str = "Child"
    child_age: int = 13
    school_level: str = "Secondary school"


class StudySessionResponse(BaseModel):
    session_id: str
    title: str
    child_name: str
    child_age: int
    school_level: str


class ExtractGoalsResponse(BaseModel):
    source_language: Literal["de", "en", "unknown"]
    raw_excerpt: str
    proposed_learning_goals: list[str]


class ConfirmGoalsRequest(BaseModel):
    goals: list[str] = Field(default_factory=list)


class SummaryResponse(BaseModel):
    german_summary: str
    english_summary: str


class CueCard(BaseModel):
    front: str
    back: str
    topic: str


class CueCardsResponse(BaseModel):
    cue_cards: list[CueCard]


class WrittenQuestion(BaseModel):
    prompt: str


class WrittenQuestionsResponse(BaseModel):
    questions: list[WrittenQuestion]


class MCQQuestionChild(BaseModel):
    id: int
    question: str
    options: list[str]


class MCQQuestionParent(MCQQuestionChild):
    correct_option_index: int
    explanation: str


class MCQChildResponse(BaseModel):
    questions: list[MCQQuestionChild]


class MCQParentResponse(BaseModel):
    questions: list[MCQQuestionParent]


class QuizAttemptRequest(BaseModel):
    answers: list[int]


class QuizAttemptResponse(BaseModel):
    score_percent: int
    correct_count: int
    total_questions: int
    points_awarded: int


class Reward(BaseModel):
    id: int
    title: str
    points_required: int
    claimed: bool = False


class RewardsResponse(BaseModel):
    total_points: int
    rewards: list[Reward]


class CreateRewardRequest(BaseModel):
    title: str
    points_required: int


class AddPointsRequest(BaseModel):
    points: int
    reason: str = "Manual adjustment"
