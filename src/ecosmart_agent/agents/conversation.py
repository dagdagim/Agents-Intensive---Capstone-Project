"""Conversational assistant for light-weight chit-chat."""

from __future__ import annotations

from typing import Dict, List

from ..models import AgentInsight
from .base import AgentBase


class ConversationalAgent(AgentBase):
    name = "conversationalist"
    _GREETING_KEYWORDS = ("hello", "hi", "hey", "yo", "morning", "evening")
    _FEELING_KEYWORDS = ("feel", "motivate", "stuck", "plan", "help", "coach")

    def can_handle(self, message: str) -> bool:
        text = message.lower()
        if any(word in text for word in self._GREETING_KEYWORDS):
            return True
        if any(word in text for word in self._FEELING_KEYWORDS):
            return True
        if text.endswith("?"):
            return True
        return False

    def handle(self, message: str, state: Dict[str, object]) -> AgentInsight:
        streak = int(state.get("conversation_streak", 0)) + 1
        state["conversation_streak"] = streak
        tone = self._classify_tone(message)
        if streak >= 4:
            recs = self._pause_recommendations()
            headline = "I'll pause until you can share a measurable habit"
            metrics = {"ideas": len(recs), "tone": "pause", "streak": streak}
            state["conversation_streak"] = 0  # reset so a future greeting starts fresh
        elif streak >= 3:
            # After two nudges, escalate to the progress coach style guidance
            recs = [
                "Let's pivot to a concrete habit — share one number (miles, minutes, watts).",
                "Mention energy, water, or commute so I can calculate impact.",
                "Or say 'reset session' to clear the slate.",
            ]
            headline = "Ready when you are to jump into specifics"
            metrics = {"ideas": len(recs), "tone": "nudge", "streak": streak}
        elif streak == 2 and tone == "greeting":
            recs = self._habit_prompt_recommendations()
            headline = "Let's log one habit so I can crunch numbers"
            metrics = {"ideas": len(recs), "tone": tone, "streak": streak}
        else:
            recs = self._build_recommendations(tone, state)
            headline = self._headline_for_tone(tone)
            metrics = {"ideas": len(recs), "tone": tone, "streak": streak}
        return AgentInsight(
            category="conversation",
            headline=headline,
            metrics=metrics,
            recommendations=recs,
        )

    def _classify_tone(self, message: str) -> str:
        lowered = message.lower()
        if any(word in lowered for word in ("stuck", "tired", "hard")):
            return "support"
        if any(word in lowered for word in ("thanks", "great", "awesome")):
            return "gratitude"
        if lowered.endswith("?"):
            return "inquiry"
        return "greeting"

    def _build_recommendations(self, tone: str, state: Dict[str, object]) -> List[str]:
        recent_topics = state.get("recent_topics", [])
        callouts = {
            "support": "Break the habit into one small measurable shift this week.",
            "gratitude": "Log what worked today so you can reuse it next week.",
            "inquiry": "Ask about one concrete habit (miles, minutes, or watts).",
            "greeting": "Share a quick stat so I can spin up a plan.",
        }
        recs = [callouts[tone]]
        if recent_topics:
            recs.append(f"We have been tracking {recent_topics[-1]} recently — want to continue?")
        recs.append("Say 'coach, recap my wins' for a fast summary.")
        return recs

    def _habit_prompt_recommendations(self) -> List[str]:
        return [
            "Pick one routine to describe with three facts: what the activity/device is, how intense it is (watts, gallons, miles), and how long it runs.",
            "Example: 'My TV draws 120W for 5 hours nightly' or 'Showers are 10 minutes with a 2 gpm head.'",
            "Call out whether it's about energy, water, or travel so I can route it to the right coach.",
        ]

    def _pause_recommendations(self) -> List[str]:
        return [
            "I'll keep the channel quiet until you share one concrete stat we can analyze.",
            "Type 'reset session' if you want to clear history and start over.",
            "When you're ready, mention a device or route plus its size (watts, gallons, miles) and duration.",
        ]

    def _headline_for_tone(self, tone: str) -> str:
        table = {
            "support": "Here to help you reset and keep momentum",
            "gratitude": "Love that energy—let's capture the wins",
            "inquiry": "Happy to answer — give me a habit snapshot",
            "greeting": "Hey there! Ready when you are",
        }
        return table[tone]
