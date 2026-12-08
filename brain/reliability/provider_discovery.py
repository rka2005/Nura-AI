"""
Neura Reliability Framework - AI Provider Discovery.
Discovers and compares official APIs, model catalogs, documentation, pricing,
rate limits, supported inputs/outputs, regional restrictions, authentication requirements,
and licensing limitations. Prefers official documentation and never trusts arbitrary downloaded code.
"""

import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict

@dataclass
class ModelCatalogItem:
    model_id: str
    provider: str
    display_name: str
    modality: List[str]            # ["text", "image", "audio", "code"]
    context_window: int
    cost_per_1m_input_usd: float
    cost_per_1m_output_usd: float
    rate_limit_rpm: int
    rate_limit_tpm: int
    regional_restrictions: List[str] = field(default_factory=list)
    license_type: str = "commercial_api"
    requires_api_key: bool = True
    is_available: bool = False
    auth_env_var: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class AIProviderDiscovery:
    """
    Catalog and live inspector of authorized AI providers and models.
    """

    _instance = None

    def __init__(self):
        self._catalog: Dict[str, ModelCatalogItem] = {}
        self._initialize_official_catalogs()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = AIProviderDiscovery()
        return cls._instance

    def _initialize_official_catalogs(self):
        """Populates curated official catalog based on official vendor documentation."""
        gemini_key = bool(os.getenv("GEMINI_API_KEY", "").strip(" \"'"))
        groq_key = bool(os.getenv("GROQ_API_KEY", "").strip(" \"'"))
        sarvam_key = bool(os.getenv("SARVAM_API_KEY", "").strip(" \"'"))
        ollama_model_name = os.getenv("OLLAMA_MODEL", "gemma3:4b").strip()
        ollama_available = False
        try:
            from brain.ollama_client import get_ollama_client
            ollama_available = get_ollama_client().is_available()
        except Exception:
            ollama_available = False

        models = [
            # Local Ollama Gemma 3 4B (Primary Local Conversational & Context Model)
            ModelCatalogItem(
                model_id=ollama_model_name,
                provider="ollama",
                display_name=f"Ollama {ollama_model_name} (Local)",
                modality=["text", "code"],
                context_window=131072,
                cost_per_1m_input_usd=0.0,
                cost_per_1m_output_usd=0.0,
                rate_limit_rpm=9999,
                rate_limit_tpm=9999999,
                license_type="open_weights_local",
                requires_api_key=False,
                auth_env_var="OLLAMA_BASE_URL",
                is_available=ollama_available
            ),
            # Google Gemini Official Models
            ModelCatalogItem(
                model_id="gemini-2.5-flash",
                provider="gemini",
                display_name="Google Gemini 2.5 Flash",
                modality=["text", "image", "audio", "video", "code"],
                context_window=1048576,
                cost_per_1m_input_usd=0.075,
                cost_per_1m_output_usd=0.30,
                rate_limit_rpm=15,
                rate_limit_tpm=1000000,
                auth_env_var="GEMINI_API_KEY",
                is_available=gemini_key
            ),
            ModelCatalogItem(
                model_id="gemini-1.5-pro",
                provider="gemini",
                display_name="Google Gemini 1.5 Pro",
                modality=["text", "image", "audio", "video", "code"],
                context_window=2097152,
                cost_per_1m_input_usd=1.25,
                cost_per_1m_output_usd=5.00,
                rate_limit_rpm=2,
                rate_limit_tpm=32000,
                auth_env_var="GEMINI_API_KEY",
                is_available=gemini_key
            ),
            ModelCatalogItem(
                model_id="gemini-1.5-flash",
                provider="gemini",
                display_name="Google Gemini 1.5 Flash",
                modality=["text", "image", "audio", "video", "code"],
                context_window=1048576,
                cost_per_1m_input_usd=0.075,
                cost_per_1m_output_usd=0.30,
                rate_limit_rpm=15,
                rate_limit_tpm=1000000,
                auth_env_var="GEMINI_API_KEY",
                is_available=gemini_key
            ),

            # Groq LPU Official Models
            ModelCatalogItem(
                model_id="qwen/qwen3.8-27b",
                provider="groq",
                display_name="Groq Qwen 3.8 27B",
                modality=["text", "code"],
                context_window=131072,
                cost_per_1m_input_usd=0.20,
                cost_per_1m_output_usd=0.40,
                rate_limit_rpm=30,
                rate_limit_tpm=60000,
                auth_env_var="GROQ_API_KEY",
                is_available=groq_key
            ),
            ModelCatalogItem(
                model_id="llama-3.3-70b-versatile",
                provider="groq",
                display_name="Groq Llama 3.3 70B",
                modality=["text", "code"],
                context_window=131072,
                cost_per_1m_input_usd=0.59,
                cost_per_1m_output_usd=0.79,
                rate_limit_rpm=30,
                rate_limit_tpm=60000,
                auth_env_var="GROQ_API_KEY",
                is_available=groq_key
            ),

            # Sarvam AI Voice & Multilingual
            ModelCatalogItem(
                model_id="bulbul:v4-flash",
                provider="sarvam",
                display_name="Sarvam AI Bulbul v4 Flash (TTS)",
                modality=["audio"],
                context_window=2000,
                cost_per_1m_input_usd=0.10,
                cost_per_1m_output_usd=0.10,
                rate_limit_rpm=60,
                rate_limit_tpm=100000,
                auth_env_var="SARVAM_API_KEY",
                is_available=sarvam_key
            ),

            # Local Fallback Engine
            ModelCatalogItem(
                model_id="local_sapi_rule_engine",
                provider="local",
                display_name="Local Rule Engine & Windows SAPI5",
                modality=["text", "audio"],
                context_window=32768,
                cost_per_1m_input_usd=0.0,
                cost_per_1m_output_usd=0.0,
                rate_limit_rpm=9999,
                rate_limit_tpm=9999999,
                requires_api_key=False,
                is_available=True
            ),
        ]

        for m in models:
            self._catalog[m.model_id] = m

    def refresh(self):
        """Re-inspects environment keys and refresh provider statuses."""
        self._initialize_official_catalogs()

    def get_catalog(self) -> List[ModelCatalogItem]:
        return list(self._catalog.values())

    def get_available_models(self, modality: Optional[str] = None) -> List[ModelCatalogItem]:
        available = [m for m in self._catalog.values() if m.is_available]
        if modality:
            available = [m for m in available if modality in m.modality]
        return available

    def compare_models(self, model_ids: List[str]) -> List[Dict[str, Any]]:
        return [self._catalog[mid].to_dict() for mid in model_ids if mid in self._catalog]

    def get_model_spec(self, model_id: str) -> Optional[ModelCatalogItem]:
        """Retrieves model specification by ID or matching keyword alias."""
        if model_id in self._catalog:
            return self._catalog[model_id]
        clean_id = model_id.lower().replace("-", "_")
        for mid, m in self._catalog.items():
            if clean_id in mid.lower() or model_id.lower() in m.display_name.lower():
                return m
        # Fallback local model match
        if "local" in clean_id:
            return self._catalog.get("local_sapi_rule_engine")
        return None
