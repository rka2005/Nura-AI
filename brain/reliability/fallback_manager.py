"""
Neura Reliability Framework - Fallback Manager.
Supports provider fallback, model fallback, local fallback, cached results,
offline behavior, exponential backoff, rate-limit handling, circuit breakers,
and clear user-facing failure messages.
"""

import time
import random
import logging
from typing import Dict, Any, List, Optional, Callable, Tuple
from brain.reliability.provider_router import ProviderRouter

logger = logging.getLogger("NeuraFallbackManager")

class FallbackManager:
    """
    Coordinates multi-stage fallbacks, retry backoff with jitter, and offline cache.
    """

    _instance = None

    def __init__(self, router: Optional[ProviderRouter] = None):
        self.router = router or ProviderRouter.get_instance()
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._cache_ttl_sec = 300.0 # 5 minutes

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = FallbackManager()
        return cls._instance

    def get_cached(self, key: str) -> Optional[Any]:
        """Retrieves non-expired cached output for offline or rate-limited fallbacks."""
        entry = self._cache.get(key)
        if entry and time.time() - entry["timestamp"] < self._cache_ttl_sec:
            return entry["data"]
        return None

    def set_cache(self, key: str, data: Any, ttl_sec: Optional[float] = None):
        """Caches operation outputs."""
        self._cache[key] = {
            "data": data,
            "timestamp": time.time(),
            "ttl": ttl_sec or self._cache_ttl_sec
        }

    def get_fallback_provider(self, primary: str, available_providers: Optional[List[str]] = None) -> str:
        """Selects the first alternative healthy provider in sequence."""
        candidates = available_providers or ["ollama", "gemini", "groq", "local"]
        for c in candidates:
            if c.lower() != primary.lower() and self.router.is_provider_available(c):
                return c
        for c in candidates:
            if c.lower() != primary.lower():
                return c
        return "local"

    def execute_with_fallback(
        self,
        operation_name: str,
        primary_callable: Callable[[], Any],
        fallback_callables: List[Tuple[str, Callable[[], Any]]],
        cache_key: Optional[str] = None,
        max_retries_per_stage: int = 2,
        initial_backoff_sec: float = 0.5
    ) -> Tuple[bool, Any, str]:
        """
        Executes primary callable with exponential backoff.
        On failure or rate limits (429), cascades through ordered fallback callables.
        If all fail, returns cached result if available or a clear user-facing explanation.
        """
        all_errors = []

        # 1. Try Primary
        for attempt in range(1, max_retries_per_stage + 1):
            try:
                start_t = time.time()
                res = primary_callable()
                latency = time.time() - start_t
                if cache_key and res:
                    self.set_cache(cache_key, res)
                return True, res, "Success (Primary)"
            except Exception as e:
                err_str = str(e)
                all_errors.append(f"Primary ({attempt}/{max_retries_per_stage}): {err_str}")
                is_rate_limit = "429" in err_str or "rate limit" in err_str.lower()
                backoff = initial_backoff_sec * (2 ** (attempt - 1)) + random.uniform(0.05, 0.2)
                if is_rate_limit:
                    backoff *= 1.5
                if attempt < max_retries_per_stage:
                    time.sleep(min(backoff, 3.0))

        # 2. Cascade through Fallbacks
        for fb_name, fb_callable in fallback_callables:
            logger.info(f"⚡ [FallbackManager] Switching to fallback stage '{fb_name}' for '{operation_name}'...")
            try:
                start_t = time.time()
                res = fb_callable()
                latency = time.time() - start_t
                if cache_key and res:
                    self.set_cache(cache_key, res)
                return True, res, f"Success via Fallback ({fb_name})"
            except Exception as e:
                all_errors.append(f"Fallback '{fb_name}': {e}")

        # 3. Cache Fallback
        if cache_key:
            cached = self.get_cached(cache_key)
            if cached is not None:
                return True, cached, "Success via Offline Cached Fallback"

        # 4. User-friendly explanation
        failure_msg = (
            f"Sir, I could not complete the operation '{operation_name}'. "
            f"All authorized providers and local fallbacks were exhausted. "
            f"Recent error: {all_errors[-1] if all_errors else 'Unknown error'}."
        )
        return False, None, failure_msg
