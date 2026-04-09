from __future__ import annotations

import json
import re
from typing import Any

from openai import OpenAI

from app.config import get_settings


settings = get_settings()


def _split_sentences(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
    cleaned = [s.strip() for s in sentences if s and len(s.strip()) > 20]
    return cleaned


def _fallback_goals(text: str) -> list[str]:
    sentences = _split_sentences(text)
    goals: list[str] = []
    for sentence in sentences[:10]:
        sentence = sentence.strip().rstrip(".")
        if len(sentence) > 120:
            sentence = sentence[:117] + "..."
        goals.append(f"Understand: {sentence}")
    return goals[:8] or ["Understand the main ideas from the document."]


def _fallback_summaries(goals: list[str]) -> dict[str, str]:
    joined = "; ".join(goals[:5])
    return {
        "de": f"Diese Lerneinheit behandelt folgende Hauptziele: {joined}. Das Kind sollte die Kernideen in einfachen Worten erklären können.",
        "en": f"This learning session focuses on these main goals: {joined}. The child should be able to explain the core ideas in simple words.",
    }


def _fallback_cue_cards(goals: list[str]) -> list[dict[str, str]]:
    cards = []
    for goal in goals[:10]:
        concept = goal.replace("Understand:", "").strip()
        cards.append(
            {
                "front": f"Was bedeutet: {concept[:60]}?",
                "back": f"Erkläre den Begriff einfach und mit einem Beispiel: {concept[:100]}",
                "topic": "Grundlagen",
            }
        )
    return cards


def _fallback_written_questions(goals: list[str]) -> list[dict[str, str]]:
    questions = []
    for goal in goals[:8]:
        concept = goal.replace("Understand:", "").strip()
        questions.append({"prompt": f"Erkläre mit deinen eigenen Worten: {concept}"})
    return questions


def _fallback_mcq(goals: list[str]) -> list[dict[str, Any]]:
    items = []
    for idx, goal in enumerate(goals[:6], start=1):
        concept = goal.replace("Understand:", "").strip()
        items.append(
            {
                "id": idx,
                "question": f"Which statement best matches this learning goal: {concept[:90]}?",
                "options": [
                    "It is a key idea from the lesson.",
                    "It is the student's home address.",
                    "It is a sports score.",
                    "It is a cooking recipe only.",
                ],
                "correct_option_index": 0,
                "explanation": "The learning goal describes a concept from the uploaded lesson material.",
            }
        )
    return items


def _call_openai(prompt: str) -> str | None:
    if not settings.openai_api_key:
        return None

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
    )
    return response.output_text


def generate_goals(text: str, child_age: int, school_level: str) -> list[str]:
    prompt = (
        "Extract 5 to 8 learning goals from the following text. "
        f"Rewrite them for a {child_age}-year-old in {school_level}. "
        "Return pure JSON as {\"goals\":[...]} only.\n\n"
        f"TEXT:\n{text[:12000]}"
    )
    try:
        result = _call_openai(prompt)
        if result:
            data = json.loads(result)
            goals = data.get("goals", [])
            if isinstance(goals, list) and goals:
                return [str(goal) for goal in goals]
    except Exception:
        pass
    return _fallback_goals(text)


def generate_summaries(goals: list[str]) -> dict[str, str]:
    prompt = (
        "Create two concise parent summaries from the following learning goals. "
        "One in German and one in English. "
        "Return pure JSON as {\"de\":...,\"en\":...}.\n\n"
        f"GOALS:\n{json.dumps(goals, ensure_ascii=False)}"
    )
    try:
        result = _call_openai(prompt)
        if result:
            data = json.loads(result)
            if data.get("de") and data.get("en"):
                return {"de": str(data["de"]), "en": str(data["en"])}
    except Exception:
        pass
    return _fallback_summaries(goals)


def generate_cue_cards(goals: list[str]) -> list[dict[str, str]]:
    prompt = (
        "Create German cue cards for a 13-year-old from the following learning goals. "
        "Return JSON as {\"cue_cards\":[{\"front\":...,\"back\":...,\"topic\":...}]}.\n\n"
        f"GOALS:\n{json.dumps(goals, ensure_ascii=False)}"
    )
    try:
        result = _call_openai(prompt)
        if result:
            data = json.loads(result)
            cards = data.get("cue_cards", [])
            if isinstance(cards, list) and cards:
                return cards
    except Exception:
        pass
    return _fallback_cue_cards(goals)


def generate_written_questions(goals: list[str]) -> list[dict[str, str]]:
    prompt = (
        "Create open written-answer questions in German for a 13-year-old from the following learning goals. "
        "Return JSON as {\"questions\":[{\"prompt\":...}]}.\n\n"
        f"GOALS:\n{json.dumps(goals, ensure_ascii=False)}"
    )
    try:
        result = _call_openai(prompt)
        if result:
            data = json.loads(result)
            questions = data.get("questions", [])
            if isinstance(questions, list) and questions:
                return questions
    except Exception:
        pass
    return _fallback_written_questions(goals)


def generate_mcq(goals: list[str]) -> list[dict[str, Any]]:
    prompt = (
        "Create an MCQ quiz for a 13-year-old from the following learning goals. "
        "Return JSON as {\"questions\":[{\"id\":1,\"question\":...,\"options\":[...],\"correct_option_index\":0,\"explanation\":...}]}.\n\n"
        f"GOALS:\n{json.dumps(goals, ensure_ascii=False)}"
    )
    try:
        result = _call_openai(prompt)
        if result:
            data = json.loads(result)
            questions = data.get("questions", [])
            if isinstance(questions, list) and questions:
                return questions
    except Exception:
        pass
    return _fallback_mcq(goals)
