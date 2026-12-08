"""
Local Ollama (gemma3:4b) LLM Client & Context Intelligence Engine for Neura AI.

Provides:
1. Fast local health check and chat/JSON generation against Ollama HTTP API.
2. Conversational communication and preference/context extraction.
3. Deep user context understanding (intent, target project, opened project awareness).
4. Grounded terminal command generation to test named or currently opened projects.
5. AI-assisted bug finding across project source files.
"""

import os
import re
import json
import time
import logging
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("NeuraOllamaClient")

DEFAULT_OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
DEFAULT_OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")


class OllamaClient:
    """Thread-safe client for local Ollama inference using gemma3:4b."""

    _instance: Optional["OllamaClient"] = None

    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        enabled: Optional[bool] = None,
    ):
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", DEFAULT_OLLAMA_BASE_URL)).strip().rstrip("/")
        self.model = (model or os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)).strip()
        if enabled is None:
            env_enabled = os.getenv("OLLAMA_ENABLED", "true").strip().lower()
            self.enabled = env_enabled not in {"0", "false", "no", "off"}
        else:
            self.enabled = bool(enabled)

        self._available_cache: Optional[bool] = None
        self._last_check_ts: float = 0.0
        self._cache_ttl_sec: float = 15.0
        self._installed_models: List[str] = []
        self._last_error: str = ""

    @classmethod
    def get_instance(cls) -> "OllamaClient":
        if cls._instance is None:
            cls._instance = OllamaClient()
        return cls._instance

    @classmethod
    def reset_instance(cls):
        cls._instance = None

    @staticmethod
    def extract_json(raw_text: str) -> Optional[Dict[str, Any]]:
        """Safely extracts a JSON object from model output, handling markdown fences."""
        if not raw_text or not isinstance(raw_text, str):
            return None
        cleaned = raw_text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned)
            cleaned = cleaned.strip()
        try:
            parsed = json.loads(cleaned)
            return parsed if isinstance(parsed, dict) else None
        except Exception:
            pass

        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start : end + 1])
                return parsed if isinstance(parsed, dict) else None
            except Exception:
                return None
        return None

    def is_available(self, force_check: bool = False) -> bool:
        """Checks whether local Ollama server is reachable and ready."""
        if not self.enabled:
            self._last_error = "Ollama is disabled via OLLAMA_ENABLED."
            return False

        now = time.time()
        if not force_check and self._available_cache is not None and (now - self._last_check_ts) < self._cache_ttl_sec:
            return self._available_cache

        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=1.8)
            if resp.status_code == 200:
                payload = resp.json() if resp.content else {}
                models = [m.get("name", "") for m in payload.get("models", []) if isinstance(m, dict)]
                self._installed_models = models
                target_prefix = self.model.split(":")[0].lower()
                has_model = (
                    not models
                    or any(m.lower() == self.model.lower() or m.lower().startswith(target_prefix) for m in models)
                )
                self._available_cache = has_model
                self._last_check_ts = now
                self._last_error = "" if has_model else f"Model '{self.model}' not found in Ollama ({models})."
                return has_model
            self._available_cache = False
            self._last_check_ts = now
            self._last_error = f"HTTP {resp.status_code} from {self.base_url}/api/tags"
            return False
        except Exception as exc:
            self._available_cache = False
            self._last_check_ts = now
            self._last_error = str(exc)
            return False

    def get_installed_models(self) -> List[str]:
        self.is_available()
        return list(self._installed_models)

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.4,
        max_tokens: Optional[int] = None,
        json_mode: bool = False,
        timeout: float = 45.0,
    ) -> Optional[str]:
        """Sends a chat completion request to local Ollama /api/chat."""
        if not self.enabled:
            return None

        target_model = (model or self.model).strip()
        options: Dict[str, Any] = {"temperature": temperature}
        if max_tokens is not None and max_tokens > 0:
            options["num_predict"] = int(max_tokens)

        payload: Dict[str, Any] = {
            "model": target_model,
            "messages": messages,
            "stream": False,
            "options": options,
        }
        if json_mode:
            payload["format"] = "json"

        try:
            resp = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=timeout,
            )
            if resp.status_code != 200:
                self._last_error = f"Ollama HTTP {resp.status_code}: {resp.text[:200]}"
                logger.warning(self._last_error)
                return None

            data = resp.json()
            content = ""
            if isinstance(data.get("message"), dict):
                content = str(data["message"].get("content", "")).strip()
            elif "response" in data:
                content = str(data.get("response", "")).strip()

            if content:
                self._available_cache = True
                self._last_check_ts = time.time()
                self._last_error = ""
                return content
            return None
        except Exception as exc:
            self._last_error = str(exc)
            self._available_cache = False
            self._last_check_ts = time.time()
            logger.debug(f"[OllamaClient] Chat request failed: {exc}")
            return None

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.4,
        max_tokens: Optional[int] = None,
        json_mode: bool = False,
        timeout: float = 45.0,
    ) -> Optional[str]:
        """Convenience single-prompt wrapper around Ollama chat."""
        messages: List[Dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=json_mode,
            timeout=timeout,
        )

    def understand_user_context(
        self,
        user_query: str,
        conversation_history: str = "",
        active_window_info: Optional[Dict[str, Any]] = None,
        user_memory_summary: str = "",
        known_projects: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Uses gemma3:4b to deeply understand the user's intent, target project,
        and contextual meaning before routing or responding.
        """
        if not user_query or not user_query.strip():
            return None

        win_ctx = json.dumps(active_window_info or {}, ensure_ascii=False)
        proj_list = ", ".join(known_projects or []) or "none listed"

        system_prompt = (
            "You are Neura's Context Understanding Engine. Analyze the user's message and context, "
            "and respond ONLY with a valid JSON object using this exact schema:\n"
            "{\n"
            '  "intent": "TEST_COMMANDS" | "FIND_BUGS" | "PROJECT_TEST" | "CONVERSATION" | "ACTION",\n'
            '  "target_project": string or null,\n'
            '  "use_current_opened_project": boolean,\n'
            '  "wants_terminal_commands": boolean,\n'
            '  "wants_bug_analysis": boolean,\n'
            '  "topic": string,\n'
            '  "context_summary": string,\n'
            '  "preferences_detected": object\n'
            "}\n"
            "Rules:\n"
            "- Set intent='TEST_COMMANDS' if the user asks what terminal/CLI commands to run to test a project.\n"
            "- Set intent='FIND_BUGS' if the user asks to find, check, detect, or analyze bugs/errors/issues in a project.\n"
            "- Set intent='PROJECT_TEST' if the user asks Neura itself to execute/run tests on the project.\n"
            "- If the user refers to 'this project', 'current project', 'opened project', or 'on screen', set use_current_opened_project=true.\n"
            "- Extract explicit project names (like Mail_automation, Neura_test_ai, etc.) into target_project."
        )

        user_prompt = (
            f"User Message: {user_query}\n"
            f"Active Window / IDE Context: {win_ctx}\n"
            f"Known Nearby Projects: {proj_list}\n"
            f"User Memory Summary: {user_memory_summary[:500]}\n"
            f"Recent Conversation: {conversation_history[:700]}\n"
        )

        raw = self.generate(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.1,
            max_tokens=350,
            json_mode=True,
            timeout=20.0,
        )
        return self.extract_json(raw) if raw else None

    @staticmethod
    def build_deterministic_test_commands(
        project_info: Dict[str, Any],
        manifest: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Generates grounded, safe terminal commands directly from discovered project files."""
        commands: List[Dict[str, Any]] = []
        test_files = manifest.get("test_files", [])
        entrypoints = manifest.get("entrypoints", [])
        pkg_scripts = manifest.get("package_scripts", {})
        has_pytest = manifest.get("has_pytest", False)
        has_req = manifest.get("has_requirements", False)
        has_pyproject = manifest.get("has_pyproject", False)
        has_go_mod = manifest.get("has_go_mod", False)
        has_cargo = manifest.get("has_cargo", False)

        py_exec = "venv\\Scripts\\python.exe" if manifest.get("has_venv") else "python"

        if test_files:
            if has_pytest:
                commands.append({
                    "command": f"{py_exec} -m pytest -v",
                    "purpose": f"Run all {len(test_files)} discovered test suites with pytest.",
                    "category": "test_suite",
                })
            commands.append({
                "command": f"{py_exec} -m unittest discover -v",
                "purpose": f"Run Python unittest discovery across {len(test_files)} test file(s).",
                "category": "test_suite",
            })
            commands.append({
                "command": f"{py_exec} -m unittest -v {test_files[0]}",
                "purpose": f"Run targeted verification on {test_files[0]}.",
                "category": "targeted_test",
            })

        if manifest.get("has_python_files"):
            commands.append({
                "command": f"{py_exec} -m compileall -q .",
                "purpose": "Verify syntax and bytecode compilation across all Python files.",
                "category": "syntax_check",
            })

        if has_req:
            commands.append({
                "command": f"{py_exec} -m pip check",
                "purpose": "Verify installed Python packages have compatible dependencies.",
                "category": "dependency_check",
            })

        if entrypoints and not test_files:
            commands.append({
                "command": f"{py_exec} {entrypoints[0]}",
                "purpose": f"Run primary Python entrypoint ({entrypoints[0]}).",
                "category": "entrypoint",
            })

        if pkg_scripts:
            if "test" in pkg_scripts:
                commands.append({
                    "command": "npm test",
                    "purpose": f"Run Node.js test script: `{pkg_scripts['test']}`.",
                    "category": "node_test",
                })
            if "lint" in pkg_scripts:
                commands.append({
                    "command": "npm run lint",
                    "purpose": f"Run linter script: `{pkg_scripts['lint']}`.",
                    "category": "lint",
                })
            if "build" in pkg_scripts:
                commands.append({
                    "command": "npm run build",
                    "purpose": f"Verify production build: `{pkg_scripts['build']}`.",
                    "category": "build",
                })

        if has_go_mod:
            commands.append({
                "command": "go test ./...",
                "purpose": "Run Go unit tests across all packages.",
                "category": "test_suite",
            })
        if has_cargo:
            commands.append({
                "command": "cargo test",
                "purpose": "Run Rust Cargo test suite.",
                "category": "test_suite",
            })
        if has_pyproject and not has_pytest and not test_files:
            commands.append({
                "command": f"{py_exec} -m pytest",
                "purpose": "Execute project tests defined via pyproject.toml.",
                "category": "test_suite",
            })

        seen = set()
        unique_cmds = []
        for item in commands:
            c = item["command"].strip()
            if c and c not in seen:
                seen.add(c)
                unique_cmds.append(item)
        return unique_cmds

    def suggest_test_commands(
        self,
        project_info: Dict[str, Any],
        manifest: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Uses gemma3:4b (with deterministic fallback) to recommend exact terminal
        commands to test a project.
        """
        baseline_commands = self.build_deterministic_test_commands(project_info, manifest)
        pname = project_info.get("project_name", "current project")

        if not self.is_available():
            return {
                "project_name": pname,
                "provider": "deterministic_fallback",
                "summary": f"Generated {len(baseline_commands)} terminal test command(s) for '{pname}' from project inspection.",
                "commands": baseline_commands,
                "notes": "Ollama server was offline; commands were derived deterministically from project files.",
            }

        system_prompt = (
            "You are Neura's Senior QA & DevOps Assistant running locally on gemma3:4b. "
            "Given real project metadata and discovered files, suggest the most useful, safe, runnable terminal commands "
            "for Windows PowerShell / CMD to test, lint, and verify the project. "
            "Respond ONLY with valid JSON matching:\n"
            "{\n"
            '  "summary": "1-2 sentence concise overview",\n'
            '  "commands": [\n'
            '    {"command": "...", "purpose": "...", "category": "test_suite|syntax_check|lint|build|dependency_check"}\n'
            "  ],\n"
            '  "notes": "short practical testing tip"\n'
            "}\n"
            "Only reference files/scripts that actually appear in the manifest. Limit to at most 6 commands."
        )

        user_prompt = (
            f"Project Info:\n{json.dumps(project_info, indent=2, ensure_ascii=False)}\n\n"
            f"Discovered Project Manifest:\n{json.dumps(manifest, indent=2, ensure_ascii=False)}\n\n"
            f"Baseline Candidate Commands:\n{json.dumps(baseline_commands, indent=2, ensure_ascii=False)}"
        )

        raw = self.generate(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.2,
            max_tokens=600,
            json_mode=True,
            timeout=35.0,
        )
        parsed = self.extract_json(raw) if raw else None

        if parsed and isinstance(parsed.get("commands"), list) and parsed["commands"]:
            cleaned_cmds: List[Dict[str, Any]] = []
            seen = set()
            for item in parsed["commands"]:
                if isinstance(item, dict) and item.get("command"):
                    cmd_txt = str(item["command"]).strip()
                    if cmd_txt and cmd_txt not in seen:
                        seen.add(cmd_txt)
                        cleaned_cmds.append({
                            "command": cmd_txt,
                            "purpose": str(item.get("purpose", "Verify project behavior.")).strip(),
                            "category": str(item.get("category", "test_suite")).strip(),
                        })
            if cleaned_cmds:
                return {
                    "project_name": pname,
                    "provider": f"ollama:{self.model}",
                    "summary": str(parsed.get("summary") or f"Recommended {len(cleaned_cmds)} terminal commands to test '{pname}'."),
                    "commands": cleaned_cmds[:6],
                    "notes": str(parsed.get("notes", "")).strip(),
                }

        return {
            "project_name": pname,
            "provider": "deterministic_fallback",
            "summary": f"Generated {len(baseline_commands)} terminal test command(s) for '{pname}'.",
            "commands": baseline_commands,
            "notes": "",
        }

    def find_bugs_with_ai(
        self,
        project_info: Dict[str, Any],
        code_snippets: List[Dict[str, Any]],
        static_findings: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Uses gemma3:4b to analyze source snippets and static findings for concrete bugs,
        edge-case defects, and actionable fixes.
        """
        pname = project_info.get("project_name", "current project")
        static_list = static_findings or []

        if not code_snippets or not self.is_available():
            return {
                "project_name": pname,
                "provider": "static_only",
                "summary": f"Completed static bug scan on '{pname}' ({len(static_list)} static findings).",
                "bugs": [],
            }

        system_prompt = (
            "You are Neura's Senior Code Reviewer & Bug Hunter running locally on gemma3:4b. "
            "Inspect the provided source code snippets carefully and identify ONLY real, concrete bugs, "
            "logic flaws, runtime crash risks, security vulnerabilities, or broken references you directly observe in the code. "
            "Do NOT invent files or line numbers not shown in the snippets.\n"
            "Respond ONLY with valid JSON matching:\n"
            "{\n"
            '  "summary": "concise 1-2 sentence summary of bug findings",\n'
            '  "bugs": [\n'
            "    {\n"
            '      "severity": "CRITICAL" | "HIGH" | "MEDIUM" | "LOW",\n'
            '      "file": "relative/file/path",\n'
            '      "line": integer_or_null,\n'
            '      "title": "short bug title",\n'
            '      "description": "exact cause observed in the snippet",\n'
            '      "fix": "concrete actionable fix"\n'
            "    }\n"
            "  ]\n"
            "}"
        )

        formatted_snippets = []
        for snip in code_snippets[:6]:
            formatted_snippets.append(
                f"=== FILE: {snip.get('file')} (lines {snip.get('start_line', 1)}-{snip.get('end_line', 1)}) ===\n"
                f"{snip.get('content', '')[:2500]}"
            )

        user_prompt = (
            f"Project: {pname}\n"
            f"Languages: {', '.join(project_info.get('languages', []))}\n"
            f"Existing Static Findings Count: {len(static_list)}\n\n"
            + "\n\n".join(formatted_snippets)
        )

        raw = self.generate(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.15,
            max_tokens=900,
            json_mode=True,
            timeout=45.0,
        )
        parsed = self.extract_json(raw) if raw else None

        if parsed and isinstance(parsed.get("bugs"), list):
            valid_bugs: List[Dict[str, Any]] = []
            for b in parsed["bugs"]:
                if not isinstance(b, dict) or not b.get("title"):
                    continue
                sev = str(b.get("severity", "MEDIUM")).upper()
                if sev not in {"CRITICAL", "HIGH", "MEDIUM", "LOW"}:
                    sev = "MEDIUM"
                line_val = b.get("line")
                try:
                    line_num = int(line_val) if line_val is not None else None
                except (TypeError, ValueError):
                    line_num = None
                valid_bugs.append({
                    "severity": sev,
                    "file": str(b.get("file", "project")).strip(),
                    "line": line_num,
                    "title": str(b.get("title", "Code Defect")).strip(),
                    "description": str(b.get("description", "")).strip(),
                    "fix": str(b.get("fix", "Review and fix the defect.")).strip(),
                })
            return {
                "project_name": pname,
                "provider": f"ollama:{self.model}",
                "summary": str(parsed.get("summary") or f"Analyzed '{pname}' with {self.model} and found {len(valid_bugs)} potential bug(s)."),
                "bugs": valid_bugs[:10],
            }

        return {
            "project_name": pname,
            "provider": "static_only",
            "summary": f"Static inspection completed on '{pname}'.",
            "bugs": [],
        }


def get_ollama_client() -> OllamaClient:
    """Returns the global OllamaClient singleton."""
    return OllamaClient.get_instance()
