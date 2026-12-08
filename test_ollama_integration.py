"""
Unit & Integration Tests for Ollama (gemma3:4b) Integration and Backend Crash Prevention in Neura AI.

Covers:
1. OllamaClient chat, JSON extraction, context understanding, test command suggestion, and bug finding
2. ProviderDiscovery, ProviderRouter, and FallbackManager registration for Ollama gemma3:4b
3. Conversation orchestrator using Ollama gemma3:4b for communication & preference/summary handling
4. Intent routing for terminal test commands and project bug discovery (<project_name> & opened project)
5. ProjectAgent & AgentOrchestrator workflows (generate_test_commands, find_project_bugs, resolve_project_workspace)
6. neura.py execute_agent_intent integration & strict exit command guard
7. ProjectAgent.run_tests subprocess isolation (NEURA_TEST_MODE, NEURA_HEADLESS, isolated input bridge)
"""

import os
import json
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from brain.ollama_client import OllamaClient, get_ollama_client
from brain.intent_router import route_intent, IntentType
from brain.agents.project_agent import ProjectAgent
from brain.agents.orchestrator import AgentOrchestrator, get_orchestrator
from brain.reliability.provider_discovery import AIProviderDiscovery
from brain.reliability.provider_router import ProviderRouter
from brain.reliability.fallback_manager import FallbackManager


class TestOllamaIntegration(unittest.TestCase):
    def setUp(self):
        OllamaClient.reset_instance()
        self.workspace = os.path.dirname(os.path.abspath(__file__))

    def tearDown(self):
        OllamaClient.reset_instance()

    def test_01_ollama_client_availability_and_chat(self):
        """Verify OllamaClient checks /api/tags and sends chat completions to gemma3:4b."""
        client = OllamaClient(base_url="http://localhost:11434", model="gemma3:4b", enabled=True)

        mock_tags_resp = MagicMock()
        mock_tags_resp.status_code = 200
        mock_tags_resp.content = b'{"models":[{"name":"gemma3:4b"}]}'
        mock_tags_resp.json.return_value = {"models": [{"name": "gemma3:4b"}]}

        mock_chat_resp = MagicMock()
        mock_chat_resp.status_code = 200
        mock_chat_resp.json.return_value = {
            "message": {"role": "assistant", "content": "Hello Sir, I am running on gemma3:4b."}
        }

        with patch("brain.ollama_client.requests.get", return_value=mock_tags_resp) as m_get, \
             patch("brain.ollama_client.requests.post", return_value=mock_chat_resp) as m_post:
            self.assertTrue(client.is_available(force_check=True))
            self.assertEqual(client.get_installed_models(), ["gemma3:4b"])
            reply = client.chat([{"role": "user", "content": "hi"}])
            self.assertEqual(reply, "Hello Sir, I am running on gemma3:4b.")
            m_get.assert_called_once()
            m_post.assert_called_once()
            self.assertEqual(m_post.call_args.kwargs["json"]["model"], "gemma3:4b")

    def test_02_ollama_context_understanding_json(self):
        """Verify gemma3:4b context understanding extracts intent and target project JSON."""
        client = OllamaClient(model="gemma3:4b", enabled=True)
        ai_payload = {
            "intent": "FIND_BUGS",
            "target_project": "Mail_automation",
            "use_current_opened_project": False,
            "wants_terminal_commands": False,
            "wants_bug_analysis": True,
            "topic": "debugging",
            "context_summary": "User wants to find bugs in Mail_automation.",
            "preferences_detected": {},
        }
        with patch.object(client, "generate", return_value=f"```json\n{json.dumps(ai_payload)}\n```"):
            ctx = client.understand_user_context("can you find bugs inside Mail_automation?")
        self.assertIsNotNone(ctx)
        self.assertEqual(ctx["intent"], "FIND_BUGS")
        self.assertEqual(ctx["target_project"], "Mail_automation")
        self.assertTrue(ctx["wants_bug_analysis"])

    def test_03_provider_discovery_router_and_fallback(self):
        """Verify Ollama gemma3:4b is registered in discovery, router, and fallback chain."""
        with patch.object(OllamaClient, "is_available", return_value=True):
            discovery = AIProviderDiscovery()
            spec = discovery.get_model_spec("gemma3:4b")
            self.assertIsNotNone(spec)
            self.assertEqual(spec.provider, "ollama")
            self.assertTrue(spec.is_available)
            self.assertFalse(spec.requires_api_key)

            router = ProviderRouter(discovery=discovery)
            selected = router.select_best_model(task_modality="text", prefer_speed=True)
            self.assertIsNotNone(selected)
            self.assertEqual(selected.provider, "ollama")
            self.assertEqual(selected.model_id, "gemma3:4b")

            offline_selected = router.select_best_model(task_modality="text", privacy_mode="offline_only")
            self.assertIsNotNone(offline_selected)
            self.assertIn(offline_selected.provider, ("ollama", "local"))

            fb = FallbackManager(router=router)
            next_p = fb.get_fallback_provider(primary="gemini")
            self.assertEqual(next_p, "ollama")

    def test_04_conversation_uses_ollama_primary(self):
        """Verify generate_ai_response, summarize_text, and llm_detect_preferences use Ollama when available."""
        from brain import conversation
        from memory.memory_manager import MemoryManager

        with tempfile.TemporaryDirectory() as tmpdir:
            mem_mgr = MemoryManager(
                user_memory_path=os.path.join(tmpdir, "user.json"),
                conv_memory_path=os.path.join(tmpdir, "conv.json"),
                legacy_memory_path=os.path.join(tmpdir, "legacy.json"),
            )
            client = get_ollama_client()
            with patch.object(client, "is_available", return_value=True), \
                 patch.object(client, "chat", return_value="Local Gemma3 response ready, Sir.") as m_chat, \
                 patch.object(client, "generate", return_value="{}"):
                reply = conversation.generate_ai_response("Explain dependency injection briefly", mem_mgr)
                self.assertEqual(reply, "Local Gemma3 response ready, Sir.")
                m_chat.assert_called_once()

            with patch.object(client, "is_available", return_value=True), \
                 patch.object(client, "generate", return_value="Discussed testing workflows."):
                self.assertEqual(conversation.summarize_text("User: hi\nNeura: hello"), "Discussed testing workflows.")

            with patch.object(client, "is_available", return_value=True), \
                 patch.object(client, "generate", return_value='{"pref_response_style": "concise"}'):
                prefs = conversation.llm_detect_preferences("keep answers concise")
                self.assertEqual(prefs, {"pref_response_style": "concise"})

    def test_05_intent_routing_commands_and_bugs(self):
        """Verify intent router classifies test commands and bug finding without breaking AGENT_PROJECT_TEST."""
        cmd_cases = [
            ("give me terminal commands to test the current project", IntentType.AGENT_PROJECT_TEST_COMMANDS, "project", None),
            ("what terminal commands to test Mail_automation project", IntentType.AGENT_PROJECT_TEST_COMMANDS, "named_project", "Mail_automation"),
            ("get terminal commands to test the opened project on screen", IntentType.AGENT_PROJECT_TEST_COMMANDS, "screen", "screen_project"),
            ("find bugs in the current project", IntentType.AGENT_PROJECT_FIND_BUGS, "project", None),
            ("find bugs in Mail_automation", IntentType.AGENT_PROJECT_FIND_BUGS, "named_project", "Mail_automation"),
            ("check bugs in the opened project", IntentType.AGENT_PROJECT_FIND_BUGS, "screen", "screen_project"),
            ("find bugs in neura.py", IntentType.AGENT_PROJECT_FIND_BUGS, "file", "neura.py"),
        ]
        for query, expected_intent, expected_type, expected_name in cmd_cases:
            intent, meta = route_intent(query)
            self.assertEqual(intent, expected_intent, f"Failed intent for '{query}'")
            if expected_type:
                self.assertEqual(meta.get("target_type"), expected_type, f"Failed target_type for '{query}'")
            if expected_name:
                self.assertEqual(meta.get("target_name"), expected_name, f"Failed target_name for '{query}'")

        intent_std, _ = route_intent("test current project on the screen")
        self.assertEqual(intent_std, IntentType.AGENT_PROJECT_TEST)

    def test_06_project_agent_test_commands_and_bug_finder(self):
        """Verify ProjectAgent generates test commands and finds static + Ollama bugs in a temp project."""
        with tempfile.TemporaryDirectory() as proj_dir:
            buggy_py = os.path.join(proj_dir, "app.py")
            with open(buggy_py, "w", encoding="utf-8") as f:
                f.write(
                    "def add_item(item, bucket=[]):\n"
                    "    try:\n"
                    "        bucket.append(item)\n"
                    "    except:\n"
                    "        pass\n"
                    "    return bucket\n"
                )
            test_py = os.path.join(proj_dir, "test_app.py")
            with open(test_py, "w", encoding="utf-8") as f:
                f.write(
                    "import unittest\n"
                    "class T(unittest.TestCase):\n"
                    "    def test_ok(self): self.assertTrue(True)\n"
                )

            agent = ProjectAgent(default_workspace=self.workspace)
            client = get_ollama_client()

            mock_cmd_json = json.dumps({
                "summary": "Use unittest discovery to test the project.",
                "commands": [
                    {"command": "python -m unittest discover -v", "purpose": "Run all unit tests", "category": "test_suite"}
                ],
                "notes": "Run from the project root."
            })
            with patch.object(client, "is_available", return_value=True), \
                 patch.object(client, "generate", return_value=mock_cmd_json):
                cmd_res = agent.generate_test_commands(proj_dir)

            self.assertTrue(cmd_res["success"])
            self.assertEqual(cmd_res["provider"], "ollama:gemma3:4b")
            self.assertTrue(any("unittest" in c["command"] for c in cmd_res["commands"]))
            self.assertTrue(os.path.exists(cmd_res["report_file"]))

            mock_bug_json = json.dumps({
                "summary": "Found mutable default and bare except issues.",
                "bugs": [
                    {
                        "severity": "HIGH",
                        "file": "app.py",
                        "line": 1,
                        "title": "Shared mutable default list in add_item",
                        "description": "Default list [] is shared across invocations.",
                        "fix": "Set bucket=None and initialize inside function."
                    }
                ]
            })
            with patch.object(client, "is_available", return_value=True), \
                 patch.object(client, "generate", return_value=mock_bug_json):
                bug_res = agent.find_project_bugs(proj_dir)

            self.assertTrue(bug_res["success"])
            self.assertEqual(bug_res["provider"], "ollama:gemma3:4b")
            titles = [f["title"] for f in bug_res["findings"]]
            self.assertTrue(any("Bare except" in t for t in titles))
            self.assertTrue(any("Mutable default" in t for t in titles))
            self.assertTrue(any("Shared mutable default" in t for t in titles))
            self.assertTrue(os.path.exists(bug_res["report_file"]))

    def test_07_orchestrator_opened_project_resolution_and_neura_handler(self):
        """Verify orchestrator resolves currently opened project on screen, neura handles intents, and exit guard is strict."""
        orch = get_orchestrator()
        fake_screen = {
            "project_name": os.path.basename(self.workspace),
            "file_name": "neura.py",
            "app_name": "Visual Studio Code",
            "window_title": f"neura.py - {os.path.basename(self.workspace)} - Visual Studio Code",
        }
        with patch.object(orch.screen_agent.desktop_ctrl, "detect_target_from_screen", return_value=fake_screen):
            ws, desc, fname = orch.resolve_project_workspace(target_name="screen_project", from_screen=True)
            self.assertEqual(os.path.abspath(ws), os.path.abspath(self.workspace))
            self.assertIn("opened project", desc)
            self.assertEqual(fname, "neura.py")

        from neura import execute_agent_intent, is_assistant_exit_command
        client = get_ollama_client()
        with patch.object(client, "is_available", return_value=False):
            intent_cmd, meta_cmd = route_intent("give me terminal commands to test current project")
            handled_cmd, summary_cmd = execute_agent_intent(intent_cmd, meta_cmd, "give me terminal commands to test current project")
            self.assertTrue(handled_cmd)
            self.assertIn("Terminal test commands", summary_cmd)

        self.assertFalse(is_assistant_exit_command("what was the exit code"))
        self.assertFalse(is_assistant_exit_command("check exit status"))
        self.assertFalse(is_assistant_exit_command("quit testing"))
        self.assertTrue(is_assistant_exit_command("exit"))
        self.assertTrue(is_assistant_exit_command("goodbye"))

    def test_08_run_tests_isolates_subprocess_environment(self):
        """Verify ProjectAgent.run_tests isolates subprocesses with NEURA_TEST_MODE and NEURA_HEADLESS."""
        with tempfile.TemporaryDirectory() as proj_dir:
            with open(os.path.join(proj_dir, "test_sample.py"), "w", encoding="utf-8") as f:
                f.write("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n")
            agent = ProjectAgent(default_workspace=self.workspace)
            with patch.object(agent, "_execute_with_live_terminal", return_value=(0, "OK")) as mock_exec:
                results, findings = agent.run_tests(proj_dir)
            self.assertEqual(results["passed_suites"], 1)
            self.assertEqual(findings, [])
            mock_exec.assert_called_once()
            extra_env = mock_exec.call_args.kwargs.get("extra_env", {})
            self.assertEqual(extra_env.get("NEURA_TEST_MODE"), "1")
            self.assertEqual(extra_env.get("NEURA_HEADLESS"), "1")
            self.assertIn("NEURA_TEST_INPUT_BRIDGE", extra_env)
            self.assertGreaterEqual(mock_exec.call_args.kwargs.get("timeout", 0), 45)


if __name__ == "__main__":
    unittest.main()
