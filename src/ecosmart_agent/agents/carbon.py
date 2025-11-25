"""Carbon emissions specialist."""

from __future__ import annotations

from typing import Dict

from ..detectors import detect_commute
from ..metrics import estimate_commute_emissions
from ..models import AgentInsight
from .base import AgentBase


class CarbonAgent(AgentBase):
    name = "carbon_analyst"

    def can_handle(self, message: str) -> bool:
        return detect_commute(message) is not None

    def handle(self, message: str, state: Dict[str, object]) -> AgentInsight:
        fact = detect_commute(message)
        assert fact is not None
        bundle = estimate_commute_emissions(fact.distance_km, fact.mode, fact.trips_per_week)
        return AgentInsight(
            category="carbon",
            headline=(
                f"{fact.mode.replace('_', ' ')} commute emits {bundle.metrics['weekly_co2_kg']} kg CO₂/wk"
            ),
            metrics=bundle.metrics,
            recommendations=bundle.suggestions,
        )
