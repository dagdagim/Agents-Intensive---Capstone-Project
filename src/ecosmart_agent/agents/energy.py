"""Energy specialist sub-agent."""

from __future__ import annotations

from typing import Dict

from ..detectors import detect_device
from ..metrics import estimate_device_energy
from ..models import AgentInsight
from .base import AgentBase


class EnergyAgent(AgentBase):
    name = "energy_analyst"

    def can_handle(self, message: str) -> bool:
        return detect_device(message) is not None

    def handle(self, message: str, state: Dict[str, object]) -> AgentInsight:
        fact = detect_device(message)
        assert fact is not None  # safeguarded by can_handle
        bundle = estimate_device_energy(fact.name, fact.watts, fact.hours_per_day)
        return AgentInsight(
            category="energy",
            headline=f"{fact.name} uses {bundle.metrics['monthly_kwh']} kWh/mo",
            metrics=bundle.metrics,
            recommendations=bundle.suggestions,
        )
