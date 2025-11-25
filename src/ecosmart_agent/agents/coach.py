"""General-purpose fallback/coaching agent."""

from __future__ import annotations

from typing import Dict

from ..models import AgentInsight
from .base import AgentBase


class GeneralCoachAgent(AgentBase):
    name = "progress_coach"

    def can_handle(self, message: str) -> bool:
        return True

    def handle(self, message: str, state: Dict[str, object]) -> AgentInsight:
        recent_topics = state.get("recent_topics", [])
        recs = [
            "Mention commute distance+mode for tailored carbon advice",
            "Share shower duration/flow to size water use",
            "Tell me about plug loads (wattage + hours) for energy insights",
        ]
        if recent_topics:
            recs.insert(0, f"Revisit your recent focus on {recent_topics[-1]} to see progress")
        return AgentInsight(
            category="general",
            headline="I need a bit more detail to run numbers",
            metrics={"ideas": len(recs)},
            recommendations=recs,
        )
