"""Shared data structures for EcoSmart agent."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class AgentInsight:
    category: str
    headline: str
    metrics: Dict[str, Any]
    recommendations: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category,
            "headline": self.headline,
            "metrics": self.metrics,
            "recommendations": self.recommendations,
        }
