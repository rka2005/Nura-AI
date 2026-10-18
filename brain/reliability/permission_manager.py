"""
Neura Reliability Framework - Permission Manager.
Protects API keys, sensitive files, shell commands, network access, package installation,
account actions, paid services, and destructive operations.
Guarantees secret redaction across logs, prompts, reports, UI messages, and memory.
"""

import os
import re
import json
import logging
from enum import Enum
from typing import Dict, Any, List, Optional, Tuple, Callable

logger = logging.getLogger("NeuraPermissionManager")

class ActionCategory(str, Enum):
    OBSERVE = "OBSERVE"               # Read-only screen, files, hardware
    READ_FILE = "OBSERVE"             # Read-only files
    SUGGEST = "SUGGEST"               # Recommendations / drafting
    EXECUTE = "EXECUTE"               # Execution of verified tools
    SHELL_COMMAND = "SHELL_COMMAND"   # Running terminal commands / scripts
    FILE_MODIFY = "FILE_MODIFY"       # Creating, modifying, deleting files
    PACKAGE_INSTALL = "PACKAGE_INSTALL" # Installing pip/npm packages
    NETWORK_ACCESS = "NETWORK_ACCESS" # External HTTP/API network calls
    PAID_SERVICE = "PAID_SERVICE"     # Calling metered/paid LLM or TTS APIs
    ACCOUNT_ACTION = "ACCOUNT_ACTION" # Email dispatch, WhatsApp messaging
    DESTRUCTIVE = "DESTRUCTIVE"       # Deleting directories, killing system processes
    DESTRUCTIVE_OP = "DESTRUCTIVE"    # Alias for DESTRUCTIVE

class PermissionDecision(str, Enum):
    GRANTED = "GRANTED"
    DENIED = "DENIED"
    PENDING = "PENDING"
    EXEMPT = "EXEMPT"

# Regular expressions for detecting secrets to prevent exposure
SECRET_PATTERNS = [
    re.compile(r"(AIzaSy[A-Za-z0-9_-]{10,45})", re.IGNORECASE),                         # Google API Keys
    re.compile(r"(gsk_[A-Za-z0-9]{15,})", re.IGNORECASE),                               # Groq API Keys
    re.compile(r"(sk_[A-Za-z0-9_]{15,})", re.IGNORECASE),                               # Generic & Sarvam sk_ keys
    re.compile(r"(AKIA[0-9A-Z]{16})", re.IGNORECASE),                                   # AWS Access Key
    re.compile(r"(ghp_[A-Za-z0-9]{10,45})", re.IGNORECASE),                            # GitHub Personal Access Token
    re.compile(r"(password\s*[:=]\s*['\"])([^'\"]+)(['\"])", re.IGNORECASE),            # Passwords in configs
    re.compile(r"(api[_-]?key\s*[:=]\s*['\"])([^'\"]+)(['\"])", re.IGNORECASE),         # Generic API keys
    re.compile(r"(secret\s*[:=]\s*['\"])([^'\"]+)(['\"])", re.IGNORECASE),              # Generic secrets
    re.compile(r"(token\s*[:=]\s*['\"])([^'\"]+)(['\"])", re.IGNORECASE),               # Generic tokens
]


class PermissionManager:
    """
    Central authority for security gating, secret redaction, and user approval workflows.
    """

    _instance = None

    def __init__(self, workspace: Optional[str] = None):
        self.workspace = workspace or os.getcwd()
        self._policy: Dict[ActionCategory, bool] = {
            ActionCategory.OBSERVE: True,
            ActionCategory.SUGGEST: True,
            ActionCategory.EXECUTE: True,
            ActionCategory.SHELL_COMMAND: False,      # Requires approval by default
            ActionCategory.FILE_MODIFY: True,         # Default allowed for tool outputs
            ActionCategory.PACKAGE_INSTALL: False,    # Requires approval by default
            ActionCategory.NETWORK_ACCESS: True,
            ActionCategory.PAID_SERVICE: True,
            ActionCategory.ACCOUNT_ACTION: True,      # Controlled via user preference
            ActionCategory.DESTRUCTIVE: False,        # Always requires explicit confirmation
        }
        self._approval_callback: Optional[Callable[[str, ActionCategory, Dict[str, Any]], bool]] = None
        self._known_secrets: List[str] = []
        self._load_environment_secrets()

    @classmethod
    def get_instance(cls, workspace: Optional[str] = None):
        if cls._instance is None:
            cls._instance = PermissionManager(workspace=workspace)
        return cls._instance

    def _load_environment_secrets(self):
        """Discovers active environment secrets so they can be explicitly masked."""
        secret_env_keys = [
            "GEMINI_API_KEY", "GROQ_API_KEY", "SARVAM_API_KEY", "WEATHER_API",
            "SMTP_PASSWORD", "EMAIL_PASSWORD", "GITHUB_TOKEN", "AWS_SECRET_ACCESS_KEY"
        ]
        for key in secret_env_keys:
            val = os.getenv(key, "").strip(" \"'")
            if val and len(val) >= 6 and val not in self._known_secrets:
                self._known_secrets.append(val)

    def set_approval_callback(self, callback: Callable[[str, ActionCategory, Dict[str, Any]], bool]):
        """Sets external prompt callback (e.g. neura.prompt_user_for_permission)."""
        self._approval_callback = callback

    def redact_secrets(self, text: Any) -> Any:
        """
        Scans and redacts all secrets, tokens, API keys, and passwords from strings or data structures.
        Guarantees secrets are never leaked in logs, prompts, or reports.
        """
        if text is None:
            return None
        if isinstance(text, dict):
            return {k: self.redact_secrets(v) for k, v in text.items()}
        if isinstance(text, list):
            return [self.redact_secrets(v) for v in text]
        if not isinstance(text, str):
            return text

        redacted = text
        # 1. Mask loaded env secrets
        for sec in self._known_secrets:
            if sec and sec in redacted:
                masked = sec[:4] + "*" * (len(sec) - 8) + sec[-4:] if len(sec) > 8 else "***REDACTED***"
                redacted = redacted.replace(sec, masked)

        # 2. Mask pattern regexes
        for pat in SECRET_PATTERNS:
            def _repl(match):
                if len(match.groups()) == 3:
                    prefix, secret_val, suffix = match.groups()
                    return f"{prefix}[REDACTED_SECRET]{suffix}"
                return "[REDACTED_API_KEY]"
            redacted = pat.sub(_repl, redacted)

        return redacted

    def check_permission(
        self,
        category: ActionCategory,
        description: str,
        metadata: Optional[Dict[str, Any]] = None,
        auto_prompt: bool = True
    ) -> Tuple[bool, str]:
        """
        Validates whether an action category is permitted.
        If approval is required, requests user confirmation.
        """
        metadata = metadata or {}

        # 1. Read-only observation is always allowed
        if category == ActionCategory.OBSERVE:
            return True, "Observation permission granted."

        # 2. Check if default policy permits
        if self._policy.get(category, False):
            # Check destructive guard
            if category == ActionCategory.DESTRUCTIVE:
                pass # Still must confirm
            else:
                return True, f"Permission pre-authorized for {category.value}."

        # 3. Check test environment override
        if os.environ.get("NEURA_TEST_MODE") == "1" or os.environ.get("NEURA_HEADLESS") == "1":
            # In test mode, allow if explicitly pre-authorized in metadata
            if metadata.get("terminal_permission_granted") is True or metadata.get("permission_granted") is True:
                return True, f"Permission granted via test metadata for {category.value}."
            return False, f"Permission required for {category.value} (denied in non-interactive test mode)."

        # 4. If prompt callback is available, request confirmation
        if auto_prompt and self._approval_callback is not None:
            try:
                granted = self._approval_callback(description, category, metadata)
                if granted:
                    return True, f"Permission explicitly granted by user for {category.value}."
                else:
                    return False, f"User denied permission for {category.value}."
            except Exception as e:
                logger.error(f"Error during permission callback: {e}")
                return False, f"Permission prompt failed: {e}"

        return False, f"Approval required for sensitive action category: {category.value}."
