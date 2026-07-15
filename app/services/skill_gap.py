"""Compares a user's current skills against a predefined role skill map."""
from __future__ import annotations

import json
from pathlib import Path

_ROLE_MAP_PATH = Path(__file__).resolve().parent.parent / "data" / "role_skill_map.json"
_ROLE_MAP: dict[str, list[str]] = json.loads(_ROLE_MAP_PATH.read_text())


def list_supported_roles() -> list[str]:
    return list(_ROLE_MAP.keys())


def get_required_skills(career_goal: str) -> list[str]:
    return _ROLE_MAP.get(career_goal.strip().lower(), [])


def analyze(current_skills: list[str], career_goal: str) -> dict:
    required = get_required_skills(career_goal)
    normalized_current = {s.strip().lower() for s in current_skills}

    matched = [s for s in required if s.lower() in normalized_current]
    missing = [s for s in required if s.lower() not in normalized_current]

    completion = (len(matched) / len(required) * 100) if required else 0.0

    return {
        "career_goal": career_goal,
        "matched_skills": matched,
        "missing_skills": missing,
        "completion_percentage": round(completion, 1),
    }
