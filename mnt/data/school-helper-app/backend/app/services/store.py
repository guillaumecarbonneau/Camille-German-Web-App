from __future__ import annotations

import itertools
from dataclasses import dataclass, field


@dataclass
class RewardRecord:
    id: int
    title: str
    points_required: int
    claimed: bool = False


@dataclass
class SessionRecord:
    session_id: str
    title: str
    child_name: str
    child_age: int
    school_level: str
    files: list[dict] = field(default_factory=list)
    extracted_text: str = ""
    source_language: str = "unknown"
    goals: list[str] = field(default_factory=list)
    german_summary: str = ""
    english_summary: str = ""
    cue_cards: list[dict] = field(default_factory=list)
    written_questions: list[dict] = field(default_factory=list)
    mcq_parent: list[dict] = field(default_factory=list)
    total_points: int = 0
    rewards: list[RewardRecord] = field(default_factory=list)


class InMemoryStore:
    def __init__(self) -> None:
        self.sessions: dict[str, SessionRecord] = {}
        self.reward_counter = itertools.count(1)

    def create_reward(self, session: SessionRecord, title: str, points_required: int) -> RewardRecord:
        reward = RewardRecord(id=next(self.reward_counter), title=title, points_required=points_required)
        session.rewards.append(reward)
        return reward


store = InMemoryStore()
