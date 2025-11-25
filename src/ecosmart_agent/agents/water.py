"""Water conservation specialist."""

from __future__ import annotations

from typing import Dict

from ..detectors import detect_shower
from ..metrics import estimate_shower_usage
from ..models import AgentInsight
from .base import AgentBase


class WaterAgent(AgentBase):
    name = "water_conservation"

    def can_handle(self, message: str) -> bool:
        return detect_shower(message) is not None

    def handle(self, message: str, state: Dict[str, object]) -> AgentInsight:
        fact = detect_shower(message)
        assert fact is not None
        bundle = estimate_shower_usage(fact.duration_min, fact.flow_lpm, fact.showers_per_day)
        return AgentInsight(
            category="water",
            headline="Shower routine insight",
            metrics=bundle.metrics,
            recommendations=bundle.suggestions,
        )
