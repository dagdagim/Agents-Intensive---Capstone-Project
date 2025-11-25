"""Base class for specialist EcoSmart agents."""

from __future__ import annotations

from typing import Dict, Optional

from ..models import AgentInsight


class AgentBase:
    name = "agent"

    def can_handle(self, message: str) -> bool:  # pragma: no cover - interface
        raise NotImplementedError

    def handle(self, message: str, state: Dict[str, object]) -> Optional[AgentInsight]:  # pragma: no cover
        raise NotImplementedError
