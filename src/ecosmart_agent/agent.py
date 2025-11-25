"""Core EcoSmart agent orchestration."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

from .agents import CarbonAgent, ConversationalAgent, EnergyAgent, GeneralCoachAgent, WaterAgent
from .models import AgentInsight


class EcoSmartAgent:
    """A tiny, rule-based sustainability assistant."""

    def __init__(self) -> None:
        self.history: List[Dict[str, str]] = []
        self.state: Dict[str, Any] = {"recent_topics": []}
        self.specialists = [EnergyAgent(), WaterAgent(), CarbonAgent(), ConversationalAgent()]
        self.fallback = GeneralCoachAgent()

    def analyze(self, message: str) -> Dict[str, Any]:
        message = message.strip()
        if not message:
            raise ValueError("Message cannot be empty")

        insights: List[AgentInsight] = []
        for specialist in self.specialists:
            if specialist.can_handle(message):
                insight = specialist.handle(message, self.state)
                if insight:
                    insights.append(insight)

        if not insights:
            insights.append(self.fallback.handle(message, self.state))
        else:
            topics: List[str] = self.state.setdefault("recent_topics", [])  # type: ignore[assignment]
            topics.append(insights[0].category)
            if len(topics) > 5:
                topics.pop(0)

        summary = self._format_summary(insights)
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "message": message,
        }
        self.history.append(record)

        return {
            "summary": summary,
            "insights": [insight.to_dict() for insight in insights],
            "history_length": len(self.history),
        }

    def reply(self, message: str) -> str:
        payload = self.analyze(message)
        lines = [payload["summary"], ""]
        for insight in payload["insights"]:
            lines.append(f"[{insight['category']}] {insight['headline']}")
            for key, value in insight["metrics"].items():
                lines.append(f"  - {key.replace('_', ' ')}: {value}")
            if insight["recommendations"]:
                lines.append("  Tips: " + "; ".join(insight["recommendations"]))
            lines.append("")
        lines.append(f"Conversations logged: {payload['history_length']}")
        return "\n".join(lines).strip()

    def _format_summary(self, insights: List[AgentInsight]) -> str:
        if not insights:
            return "Share a habit and I'll crunch the impact."
        first = insights[0]
        if first.category == "general":
            return "I need a bit more detail to run the numbers."
        categories = ", ".join(ins.category for ins in insights)
        return f"Mapped sustainability opportunities in: {categories}."
