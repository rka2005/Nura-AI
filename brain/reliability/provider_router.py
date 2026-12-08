"""
Neura Reliability Framework - Provider Router.
Selects the best available AI provider based on capability, quality, latency,
reliability, cost, privacy, availability, and user preferences.
Integrates circuit breakers and real-time provider switching.
"""

import time
import logging
from enum import Enum
from typing import Dict, Any, List, Optional, Tuple
from brain.reliability.provider_discovery import AIProviderDiscovery, ModelCatalogItem

logger = logging.getLogger("NeuraProviderRouter")

class CircuitState(str, Enum):
    CLOSED = "CLOSED"       # Normal operation
    OPEN = "OPEN"           # Tripped due to failures; bypass provider
    HALF_OPEN = "HALF_OPEN" # Testing provider recovery

class ProviderRouter:
    """
    Intelligent routing and failover engine across Gemini, Groq, Sarvam, and Local engines.
    """

    _instance = None

    def __init__(self, discovery: Optional[AIProviderDiscovery] = None):
        self.discovery = discovery or AIProviderDiscovery.get_instance()
        self._circuit_breakers: Dict[str, Dict[str, Any]] = {}
        self._metrics: Dict[str, Dict[str, Any]] = {}

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = ProviderRouter()
        return cls._instance

    def _get_circuit(self, provider: str) -> Dict[str, Any]:
        if provider not in self._circuit_breakers:
            self._circuit_breakers[provider] = {
                "state": CircuitState.CLOSED,
                "consecutive_failures": 0,
                "last_failure_time": 0.0,
                "trip_cooldown_sec": 45.0
            }
        cb = self._circuit_breakers[provider]
        # Check if OPEN cooldown has elapsed -> move to HALF_OPEN
        if cb["state"] == CircuitState.OPEN and time.time() - cb["last_failure_time"] > cb["trip_cooldown_sec"]:
            cb["state"] = CircuitState.HALF_OPEN
        return cb

    def record_success(self, provider: str, model_id: Optional[str] = None, latency_sec: float = 0.0, latency_ms: float = 0.0):
        """Records successful invocation and resets circuit breaker failures."""
        cb = self._get_circuit(provider)
        cb["state"] = CircuitState.CLOSED
        cb["consecutive_failures"] = 0

        tot_lat = latency_sec or (latency_ms / 1000.0)
        if provider not in self._metrics:
            self._metrics[provider] = {"total_calls": 0, "successful_calls": 0, "failed_calls": 0, "total_latency": 0.0}
        m = self._metrics[provider]
        m["total_calls"] += 1
        m["successful_calls"] += 1
        m["total_latency"] += tot_lat

    def record_failure(self, provider: str, model_id: Optional[str] = None, error: str = "", error_msg: str = ""):
        """Records provider failure and trips circuit breaker if threshold is reached."""
        cb = self._get_circuit(provider)
        cb["consecutive_failures"] += 1
        cb["last_failure_time"] = time.time()
        err = error or error_msg or "Unknown error"

        if provider not in self._metrics:
            self._metrics[provider] = {"total_calls": 0, "successful_calls": 0, "failed_calls": 0, "total_latency": 0.0}
        m = self._metrics[provider]
        m["total_calls"] += 1
        m["failed_calls"] += 1

        if cb["consecutive_failures"] >= 3:
            cb["state"] = CircuitState.OPEN
            logger.warning(f"⚡ [CircuitBreaker] Tripped OPEN for provider '{provider}' after {cb['consecutive_failures']} consecutive errors: {err}")

    def get_circuit_status(self, provider: str) -> str:
        """Returns the current state string (CLOSED, OPEN, HALF_OPEN) of a provider."""
        cb = self._get_circuit(provider)
        state = cb["state"]
        return state.value if hasattr(state, "value") else str(state)

    def is_provider_available(self, provider: str) -> bool:
        cb = self._get_circuit(provider)
        return cb["state"] != CircuitState.OPEN

    def select_provider(self, task_type: str = "conversational", prefer_speed: bool = True, **kw):
        """Selects provider and wraps in structured decision object."""
        model = self.select_best_model(task_modality="text", prefer_speed=prefer_speed, **kw)
        class RoutingDecision:
            def __init__(self, m):
                self.model = m
                self.provider = m.provider if m else "local"
        return RoutingDecision(model)

    def select_best_model(
        self,
        task_modality: str = "text",
        prefer_speed: bool = True,
        prefer_quality: bool = False,
        privacy_mode: str = "standard", # "standard", "offline_only"
        user_preference: Optional[str] = None
    ) -> Optional[ModelCatalogItem]:
        """
        Dynamically evaluates candidate models and selects optimal provider.
        """
        self.discovery.refresh()
        candidates = self.discovery.get_available_models(modality=task_modality)

        if privacy_mode == "offline_only":
            candidates = [c for c in candidates if c.provider in ("ollama", "local")]

        # Filter out providers currently OPEN in circuit breaker
        healthy_candidates = [c for c in candidates if self.is_provider_available(c.provider)]
        if not healthy_candidates:
            # If all external circuits are OPEN, fall back to local engine
            local_models = [c for c in candidates if c.provider in ("ollama", "local")]
            return local_models[0] if local_models else None

        # User preference match
        if user_preference:
            for c in healthy_candidates:
                if user_preference.lower() in c.model_id.lower() or user_preference.lower() in c.provider.lower():
                    return c

        # Prefer local Ollama (gemma3:4b) when available for conversational & code tasks
        import os
        primary_pref = os.getenv("NEURA_PRIMARY_LLM", "ollama").strip().lower()
        if primary_pref == "ollama":
            ollama_models = [c for c in healthy_candidates if c.provider == "ollama"]
            if ollama_models:
                return ollama_models[0]

        # If speed is preferred (e.g. conversational small talk)
        if prefer_speed:
            # Groq models are fastest for pure text
            groq_models = [c for c in healthy_candidates if c.provider == "groq"]
            if groq_models:
                return groq_models[0]

        # Quality or multimodal vision: Gemini is best
        gemini_models = [c for c in healthy_candidates if c.provider == "gemini"]
        if gemini_models:
            return gemini_models[0]

        return healthy_candidates[0]
