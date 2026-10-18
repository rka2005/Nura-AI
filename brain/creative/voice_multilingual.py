"""
Neura Creative Capabilities - Multilingual Voice Engine.
Detects language and coordinates multilingual speech input and speech synthesis.
Supports English, Hindi, Bengali, Spanish, French, German, and others via Sarvam AI,
Google Text-to-Speech, and Windows SAPI5.
"""

import os
import re
import json
from typing import Dict, Any, List, Optional, Tuple

class VoiceMultilingualEngine:
    """
    Coordinates language detection, multilingual TTS routing, and speech profile adaptation.
    """

    # Language identification heuristics & regex script matchers
    SCRIPTS = {
        "hi": re.compile(r"[\u0900-\u097F]"),  # Devanagari (Hindi, Marathi)
        "bn": re.compile(r"[\u0980-\u09FF]"),  # Bengali
        "ta": re.compile(r"[\u0B80-\u0BFF]"),  # Tamil
        "te": re.compile(r"[\u0C00-\u0C7F]"),  # Telugu
        "ja": re.compile(r"[\u3040-\u30FF\u4E00-\u9FFF]"), # Japanese
        "ar": re.compile(r"[\u0600-\u06FF]"),  # Arabic
    }

    LANGUAGE_NAMES = {
        "en": "English",
        "hi": "Hindi",
        "bn": "Bengali",
        "ta": "Tamil",
        "te": "Telugu",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "ja": "Japanese"
    }

    LOCALE_MAP = {
        "hi": "hi-IN",
        "bn": "bn-IN",
        "ta": "ta-IN",
        "te": "te-IN",
        "en": "en-IN",
        "es": "es-ES",
        "fr": "fr-FR",
        "de": "de-DE",
        "ja": "ja-JP",
        "ar": "ar-SA"
    }

    def __init__(self):
        self.default_lang = os.getenv("NEURA_TTS_LANGUAGE", "en-IN")

    def detect_language(self, text: str, full_locale: bool = True) -> str:
        """
        Determines the language code of input text using script analysis and keywords.
        Returns BCP-47 locale code (e.g. 'en-IN', 'hi-IN', 'bn-IN') if full_locale is True,
        or ISO 639-1 code ('en', 'hi', 'bn').
        """
        if not text:
            return "en-IN" if full_locale else "en"

        detected = "en"
        for code, pattern in self.SCRIPTS.items():
            if pattern.search(text):
                detected = code
                break

        if detected == "en":
            t_lower = text.lower()
            if any(w in t_lower.split() for w in ["hola", "buenos", "gracias", "por", "favor", "como", "estas"]):
                detected = "es"
            elif any(w in t_lower.split() for w in ["bonjour", "merci", "oui", "salut", "comment"]):
                detected = "fr"
            elif any(w in t_lower.split() for w in ["hallo", "danke", "guten", "tag", "bitte"]):
                detected = "de"
            elif any(w in t_lower.split() for w in ["namaste", "kaise", "kya", "dhanyawad", "shukriya"]):
                detected = "hi"
            elif any(w in t_lower.split() for w in ["kothay", "a6u", "achho", "kemon", "bhalo"]):
                detected = "bn"

        return self.LOCALE_MAP.get(detected, "en-IN") if full_locale else detected

    def get_preferred_voice_backend(self, lang_code: str) -> Dict[str, Any]:
        """
        Selects the optimal TTS provider and speaker configuration for the target language.
        """
        # Indian languages are routed through Sarvam AI
        if lang_code in ["hi", "bn", "ta", "te"]:
            target_code = f"{lang_code}-IN"
            speaker = "ishita_enhi_companion" if lang_code == "hi" else "ananya"
            return {
                "provider": "sarvam",
                "target_language_code": target_code,
                "model": "bulbul:v4-flash",
                "speaker": speaker
            }

        # Default Indian English or Global English
        return {
            "provider": "sarvam" if os.getenv("SARVAM_API_KEY") else "local_sapi",
            "target_language_code": "en-IN",
            "model": "bulbul:v4-flash",
            "speaker": "ishita_enhi_companion"
        }
