"""
Neura Reliability Framework - Conversation Manager.
Supports continuous multi-turn conversations, context windows, summarization,
topic changes, interruptions, clarification questions, task resumption,
cancellation, and recovery after errors or restarts.
Preserves important context without sending unbounded history to model calls.
"""

import time
import json
import logging
from typing import Dict, Any, List, Optional, Tuple, Callable

logger = logging.getLogger("NeuraConversationManager")

class ConversationTurn:
    def __init__(self, role: str, content: str, timestamp: Optional[float] = None, metadata: Optional[Dict[str, Any]] = None):
        self.role = role # "user", "assistant", "system"
        self.content = content
        self.timestamp = timestamp or time.time()
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }

class ConversationManager:
    """
    Stateful multi-turn dialog manager with context sliding window, topic tracking,
    and automatic recovery.
    """

    def __init__(self, max_history_turns: int = 10, max_tokens_estimate: int = 4000, max_turns: Optional[int] = None):
        self.max_history_turns = max_turns or max_history_turns
        self.max_tokens_estimate = max_tokens_estimate
        self._history: List[ConversationTurn] = []
        self._rolling_summary: str = ""
        self._current_topic: str = "general"
        self._interrupted_task: Optional[Dict[str, Any]] = None

    def add_user_message(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> ConversationTurn:
        """Records a user utterance and evaluates topic transition."""
        self._detect_topic_change(text)
        turn = ConversationTurn(role="user", content=text, metadata=metadata)
        self._history.append(turn)
        self._prune_and_summarize()
        return turn

    def add_assistant_message(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> ConversationTurn:
        """Records assistant response."""
        turn = ConversationTurn(role="assistant", content=text, metadata=metadata)
        self._history.append(turn)
        self._prune_and_summarize()
        return turn

    def _detect_topic_change(self, user_text: str):
        """Simple heuristic topic classifier for natural conversation context."""
        t_low = user_text.lower()
        if any(w in t_low for w in ["weather", "temperature", "rain", "forecast"]):
            self._current_topic = "weather"
        elif any(w in t_low for w in ["music", "song", "play", "track", "youtube"]):
            self._current_topic = "media"
        elif any(w in t_low for w in ["code", "test", "python", "bug", "terminal", "syntax"]):
            self._current_topic = "programming"
        elif any(w in t_low for w in ["alarm", "timer", "reminder", "schedule"]):
            self._current_topic = "alerts"
        elif any(w in t_low for w in ["screen", "window", "ocr", "display"]):
            self._current_topic = "vision"

    def _prune_and_summarize(self):
        """Slides the context window and retains rolling summary of evicted turns."""
        if len(self._history) > self.max_history_turns:
            evicted = self._history[:-self.max_history_turns]
            self._history = self._history[-self.max_history_turns:]

            # Aggregate into rolling summary
            evicted_text = " ".join(f"{t.role}: {t.content}" for t in evicted)
            if self._rolling_summary:
                self._rolling_summary = f"{self._rolling_summary} Earlier, the conversation touched on: {evicted_text[:200]}..."
            else:
                self._rolling_summary = f"Earlier summary: {evicted_text[:250]}..."

    def save_task_for_resumption(self, task_state: Dict[str, Any]):
        """Caches an interrupted task for subsequent continuation."""
        self._interrupted_task = task_state

    def resume_interrupted_task(self) -> Optional[Dict[str, Any]]:
        """Retrieves and clears interrupted task on user resumption command."""
        t = self._interrupted_task
        self._interrupted_task = None
        return t

    def get_prompt_context(self) -> str:
        """Builds clean, token-bounded conversation context for model requests."""
        parts = []
        if self._rolling_summary:
            parts.append(f"### Previous Context Summary:\n{self._rolling_summary}")
        if self._current_topic != "general":
            parts.append(f"### Current Active Topic: {self._current_topic}")

        history_lines = []
        for turn in self._history[-6:]:
            prefix = "User" if turn.role == "user" else "Neura"
            history_lines.append(f"{prefix}: {turn.content}")

        if history_lines:
            parts.append("### Recent Conversation:\n" + "\n".join(history_lines))

        return "\n\n".join(parts)

    def get_active_context(self) -> List[Dict[str, Any]]:
        """Returns the active list of conversation turns as dictionaries."""
        return [turn.to_dict() for turn in self._history]

    def clear(self):
        self._history.clear()
        self._rolling_summary = ""
        self._current_topic = "general"
        self._interrupted_task = None
