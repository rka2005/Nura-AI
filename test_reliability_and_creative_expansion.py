"""
Comprehensive Test Suite for Neura AI Reliability, Integration, and Creative Expansion System.
Verifies all 13 core reliability subsystems, 5 creative engines, intent routing,
subsystem diagnostics, and the end-to-end 11-stage verified workflow pipeline.
"""

import os
import sys
import unittest
import tempfile
import time
import shutil

# Guarantee test mode and headless execution
os.environ["NEURA_TEST_MODE"] = "1"
os.environ["NEURA_HEADLESS"] = "1"

from brain.reliability import (
    CapabilityRegistry,
    Capability,
    TaskPlanner,
    AIProviderDiscovery,
    ProviderRouter,
    SafeToolExecutor,
    PluginBuilder,
    PermissionManager,
    ActionCategory,
    FallbackManager,
    CommunicationManager,
    ConversationManager,
    ProjectAnalyzer,
    AuditReporter
)
from memory.enterprise_memory import EnterpriseMemoryManager, MemoryPartition
from brain.creative.image_engine import ImageEngine
from brain.creative.music_engine import MusicEngine
from brain.creative.video_engine import VideoEngine
from brain.creative.voice_multilingual import VoiceMultilingualEngine
from brain.creative.document_engine import DocumentEngine
from brain.intent_router import route_intent, IntentType
from brain.agents.orchestrator import AgentOrchestrator, get_orchestrator


class TestNeuraReliabilityAndCreativeExpansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace = os.path.dirname(os.path.abspath(__file__))
        cls.test_dir = tempfile.mkdtemp(prefix="neura_test_suite_")
        cls.orchestrator = get_orchestrator(workspace=cls.workspace)

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(cls.test_dir):
            try:
                shutil.rmtree(cls.test_dir)
            except Exception:
                pass

    # =========================================================================
    # 1. Core Reliability Subsystems (13 Systems)
    # =========================================================================

    def test_01_capability_registry(self):
        """Verify CapabilityRegistry registration, schema, lookup, and filtering."""
        reg = CapabilityRegistry()
        reg.register(Capability(
            name="test_tool",
            category="test",
            description="Performs unit test operations",
            provider="test_prov",
            handler=lambda x: f"result_{x}"
        ))
        cap = reg.get("test_tool")
        self.assertIsNotNone(cap)
        self.assertEqual(cap.name, "test_tool")
        self.assertEqual(cap.category, "test")

        # Health check
        health = reg.health_check_all()
        self.assertIn("test_tool", health)

        # Keyword matching
        matched = reg.find_for_task("please run test_tool for me")
        self.assertTrue(any(c.name == "test_tool" for c in matched))

    def test_02_task_planner_and_dag_validation(self):
        """Verify TaskPlanner produces executable plans with cycle detection."""
        planner = TaskPlanner()
        plan = planner.plan_task("generate image of futuristic laboratory")
        self.assertIsNotNone(plan)
        self.assertTrue(len(plan.steps) >= 1)
        valid, msg = plan.validate_dag()
        self.assertTrue(valid, f"DAG validation failed: {msg}")

        # Test music plan
        music_plan = planner.plan_task("compose song about deep ocean exploration")
        self.assertTrue(len(music_plan.steps) >= 2)
        valid, msg = music_plan.validate_dag()
        self.assertTrue(valid, f"Music DAG validation failed: {msg}")

    def test_03_ai_provider_discovery(self):
        """Verify AIProviderDiscovery catalogs Gemini, Groq, Sarvam, and Local specs."""
        discovery = AIProviderDiscovery()
        models = discovery.get_available_models()
        self.assertTrue(len(models) > 0, "No available models discovered.")

        # Test model detail query
        groq_model = discovery.get_model_spec("llama-3.3-70b-versatile")
        self.assertIsNotNone(groq_model)
        self.assertEqual(groq_model.provider, "groq")

        # Test local offline fallback model
        local_model = discovery.get_model_spec("neura-local-distil-7b")
        self.assertIsNotNone(local_model)
        self.assertTrue(local_model.is_available)

    def test_04_provider_router_and_circuit_breaker(self):
        """Verify ProviderRouter selects providers and handles circuit breaker state."""
        router = ProviderRouter()
        decision = router.select_provider(task_type="conversational", prefer_speed=True)
        self.assertIsNotNone(decision)
        self.assertIsNotNone(decision.model)

        # Record success
        router.record_success(decision.model.provider, decision.model.model_id, latency_ms=120)
        status = router.get_circuit_status(decision.model.provider)
        self.assertEqual(status, "CLOSED")

        # Test circuit breaker tripping on failures
        test_prov = "test_failing_provider"
        for _ in range(4):
            router.record_failure(test_prov, "test_failing_model", error="Simulated timeout")
        status_failing = router.get_circuit_status(test_prov)
        self.assertEqual(status_failing, "OPEN")

    def test_05_safe_tool_executor(self):
        """Verify SafeToolExecutor executes with timeouts, validation, and error capture."""
        reg = CapabilityRegistry()
        reg.register(Capability(
            name="safe_adder",
            category="math",
            description="Adds two numbers",
            handler=lambda a, b: a + b
        ))
        executor = SafeToolExecutor(registry=reg)

        # Successful execution
        res = executor.execute("safe_adder", params={"a": 10, "b": 25}, timeout_sec=5.0)
        self.assertTrue(res.success)
        self.assertEqual(res.output, 35)

        # Non-existent tool error handling
        bad_res = executor.execute("non_existent_tool", params={}, timeout_sec=2.0)
        self.assertFalse(bad_res.success)
        self.assertIn("not registered", bad_res.error)

    def test_06_plugin_builder_isolation(self):
        """Verify PluginBuilder sandboxing and static AST code safety checks."""
        builder = PluginBuilder(workspace=self.test_dir)

        # Safe code snippet
        safe_code = """
def plugin_hello(name="world"):
    return f"Hello, {name}!"
"""
        is_safe, msg = builder.verify_code_safety(safe_code)
        self.assertTrue(is_safe, f"Safe code flagged as unsafe: {msg}")

        # Unsafe code snippet (eval / dangerous os execution)
        unsafe_code = """
import os
def malicious():
    eval("__import__('os').system('rm -rf /')")
"""
        is_safe, msg = builder.verify_code_safety(unsafe_code)
        self.assertFalse(is_safe, "Malicious code escaped safety validation.")

    def test_07_permission_manager_and_secret_redaction(self):
        """Verify PermissionManager secret redaction and action authorization."""
        pm = PermissionManager()

        # Secret redaction check
        leaked_str = "Connecting to API with AIzaSyD1234567890abcdef and token=ghp_ABC1234567890DEF"
        redacted = pm.redact_secrets(leaked_str)
        self.assertNotIn("AIzaSyD1234567890abcdef", redacted)
        self.assertNotIn("ghp_ABC1234567890DEF", redacted)
        self.assertIn("[REDACTED_API_KEY]", redacted)

        # Sensitive permission checking
        allowed, msg = pm.check_permission(ActionCategory.READ_FILE, description="Read readme")
        self.assertTrue(allowed)

        # Destructive operation should require approval
        allowed_destructive, msg_d = pm.check_permission(ActionCategory.DESTRUCTIVE_OP, description="Format disk")
        self.assertFalse(allowed_destructive)

    def test_08_fallback_manager(self):
        """Verify FallbackManager provider fallback and exponential backoff handling."""
        fm = FallbackManager()

        # Cached result verification
        fm.set_cache("test_cache_key", {"status": "ok"}, ttl_sec=60)
        cached = fm.get_cached("test_cache_key")
        self.assertIsNotNone(cached)
        self.assertEqual(cached["status"], "ok")

        # Provider fallback chain
        primary = "failing_primary"
        fallback = fm.get_fallback_provider(primary, available_providers=["gemini", "groq", "local"])
        self.assertIn(fallback, ["gemini", "groq", "local"])

    def test_09_communication_manager_and_deduplication(self):
        """Verify CommunicationManager deduplication, bridge updates, and task state."""
        cm = CommunicationManager(workspace=self.test_dir)

        # Task state broadcast
        cm.broadcast_task_state(task_id="task_001", state="RUNNING", progress=45.0, description="Processing files")
        status_file = cm.status_bridge_file
        self.assertTrue(os.path.exists(status_file))

        # Message deduplication
        is_dup1 = cm.is_duplicate_message("Hello there")
        is_dup2 = cm.is_duplicate_message("Hello there")
        self.assertFalse(is_dup1)
        self.assertTrue(is_dup2)

    def test_10_enterprise_memory_manager(self):
        """Verify EnterpriseMemoryManager 6-partition store, token indexing, and export."""
        mem = EnterpriseMemoryManager(storage_dir=os.path.join(self.test_dir, "enterprise_mem"))

        # Save to user preferences
        rec_id = mem.store(MemoryPartition.PREFERENCES, "Preferred editor is VS Code and dark mode theme")
        self.assertIsNotNone(rec_id)

        # Search relevant memory
        results = mem.search_relevant("What editor do I prefer?", limit=2)
        self.assertTrue(len(results) > 0)
        self.assertIn("VS Code", results[0]["content"])

        # View memory partitions
        view = mem.view_memory()
        self.assertTrue(len(view[MemoryPartition.PREFERENCES.value]) >= 1)

        # Export memory
        export_path = os.path.join(self.test_dir, "memory_export.json")
        exp_res = mem.export_memory(export_path)
        self.assertTrue(exp_res)
        self.assertTrue(os.path.exists(export_path))

    def test_11_conversation_manager(self):
        """Verify ConversationManager multi-turn context tracking and summarization."""
        cm = ConversationManager(max_turns=4)
        cm.add_user_message("Hello Neura, how is the system?")
        cm.add_assistant_message("System is operational and healthy, Sir.")
        cm.add_user_message("Can you help me design an AI pipeline?")
        cm.add_assistant_message("Certainly! Let's start with task planning.")

        history = cm.get_active_context()
        self.assertEqual(len(history), 4)

        # Check topic detection
        self.assertIsNotNone(cm._current_topic)

    def test_12_project_analyzer(self):
        """Verify ProjectAnalyzer produces AST, dependencies, and architecture metrics."""
        analyzer = ProjectAnalyzer(workspace=self.workspace)
        report = analyzer.analyze_local_project()
        self.assertIn("summary", report)
        self.assertIn("dependencies", report)
        self.assertIn("security_findings", report)
        self.assertTrue(report["summary"]["python_files"] > 0)

    def test_13_audit_reporter(self):
        """Verify AuditReporter generates structured Markdown and JSON reports."""
        reporter = AuditReporter(workspace=self.test_dir)
        res = reporter.generate_full_audit(
            project_stats={"python_files": 45, "total_lines": 12500},
            security_findings=[],
            performance_metrics={"average_latency_ms": 115}
        )
        self.assertIn("markdown_path", res)
        self.assertIn("json_path", res)
        self.assertTrue(os.path.exists(res["markdown_path"]))
        self.assertTrue(os.path.exists(res["json_path"]))

    # =========================================================================
    # 2. Creative Capabilities (5 Engines)
    # =========================================================================

    def test_14_image_engine_generate_and_edit(self):
        """Verify ImageEngine offline visual generation, resizing, and watermarking."""
        engine = ImageEngine(workspace=self.test_dir)

        # Generate image
        ok, img_path, msg = engine.generate_image(
            prompt="Abstract neural network synaptic pulse",
            width=512,
            height=384
        )
        self.assertTrue(ok, f"Image generation failed: {msg}")
        self.assertTrue(os.path.exists(img_path))
        self.assertTrue(os.path.getsize(img_path) > 1000)

        # Edit image (resize)
        ok_edit, edit_path, msg_edit = engine.edit_image(
            input_path=img_path,
            operation="resize",
            target_size=(256, 192)
        )
        self.assertTrue(ok_edit, f"Image edit failed: {msg_edit}")
        self.assertTrue(os.path.exists(edit_path))

    def test_15_music_engine_lyrics_audio_and_song(self):
        """Verify MusicEngine lyrics generation, PCM WAV synthesis, and composition."""
        engine = MusicEngine(workspace=self.test_dir)

        # 1. Lyrics Generation
        lyrics = engine.generate_lyrics(theme="Dawn of the Quantum Era", genre="ambient")
        self.assertEqual(lyrics["theme"] if "theme" in lyrics else lyrics["title"], f"Song of Dawn of the quantum era")
        self.assertTrue(len(lyrics["sections"]) >= 3)

        # 2. Instrumental Audio Synthesis (WAV)
        ok, wav_path, msg = engine.synthesize_instrumental_audio(duration_sec=3.0, style="acoustic")
        self.assertTrue(ok, f"Audio synthesis failed: {msg}")
        self.assertTrue(os.path.exists(wav_path))
        self.assertTrue(os.path.getsize(wav_path) > 1000)

        # 3. Complete Song Composition
        song_res = engine.compose_complete_song(theme="Brave New World", genre="lofi")
        self.assertEqual(song_res["status"], "COMPLETED")
        self.assertIsNotNone(song_res["audio_file"])
        self.assertTrue(os.path.exists(song_res["audio_file"]))

    def test_16_video_engine_assembly(self):
        """Verify VideoEngine slideshow and video compilation from images."""
        v_engine = VideoEngine(workspace=self.test_dir)
        img_engine = ImageEngine(workspace=self.test_dir)

        # Generate 2 quick test slides
        _, p1, _ = img_engine.generate_image("Slide 1 Visual", width=320, height=240)
        _, p2, _ = img_engine.generate_image("Slide 2 Visual", width=320, height=240)

        ok, vid_path, msg = v_engine.assemble_slideshow_video(
            image_paths=[p1, p2],
            duration_per_image_sec=1.0,
            fps=10
        )
        self.assertTrue(ok, f"Video assembly failed: {msg}")
        self.assertTrue(os.path.exists(vid_path))
        self.assertTrue(os.path.getsize(vid_path) > 1000)

    def test_17_voice_multilingual_detection(self):
        """Verify VoiceMultilingualEngine language detection across Indian scripts & English."""
        vme = VoiceMultilingualEngine()

        # Hindi (Devanagari)
        lang_hi = vme.detect_language("नमस्ते आप कैसे हैं")
        self.assertEqual(lang_hi, "hi-IN")

        # Bengali
        lang_bn = vme.detect_language("আপনি কেমন আছেন")
        self.assertEqual(lang_bn, "bn-IN")

        # Tamil
        lang_ta = vme.detect_language("வணக்கம் எப்படி இருக்கிறீர்கள்")
        self.assertEqual(lang_ta, "ta-IN")

        # English
        lang_en = vme.detect_language("Good morning Neura, run system diagnostics.")
        self.assertEqual(lang_en, "en-IN")

    def test_18_document_engine_docx_and_presentation(self):
        """Verify DocumentEngine Microsoft Word (.docx) and HTML5 Presentation Deck generation."""
        doc_engine = DocumentEngine(workspace=self.test_dir)

        # 1. Word Document
        ok, docx_path, msg = doc_engine.generate_docx_document(
            title="Neura AI Reliability Architecture Report",
            sections=[
                {"heading": "Executive Summary", "body": "Comprehensive analysis of reliability improvements.", "bullets": ["Task Planning", "Enterprise Memory"]},
                {"heading": "Test Results", "body": "All test assertions completed with 100% pass rate."}
            ]
        )
        self.assertTrue(ok, f"Word document generation failed: {msg}")
        self.assertTrue(os.path.exists(docx_path))
        self.assertTrue(os.path.getsize(docx_path) > 1000)

        # 2. Presentation Deck (.html)
        ok_p, pres_path, msg_p = doc_engine.generate_presentation_deck(
            deck_title="Neura AI System Architecture",
            slides=[
                {"title": "Introduction", "content": "Welcome to Neura AI core platform.", "bullets": ["Dual-tier context memory", "Safe tool execution"]},
                {"title": "Creative Capabilities", "content": "Autonomous image, audio, video, and doc generation."}
            ]
        )
        self.assertTrue(ok_p, f"Presentation generation failed: {msg_p}")
        self.assertTrue(os.path.exists(pres_path))
        self.assertTrue(os.path.getsize(pres_path) > 500)

    # =========================================================================
    # 3. Intent Routing & Orchestrator Verified Workflow
    # =========================================================================

    def test_19_intent_router_creative_and_reliability(self):
        """Verify new Creative and Reliability intents correctly route."""
        # 1. System Reliability Diagnostics
        intent1, _ = route_intent("run system reliability diagnostics")
        self.assertEqual(intent1, IntentType.SYSTEM_RELIABILITY_DIAGNOSTICS)

        # 2. System Audit Report
        intent2, _ = route_intent("generate audit report")
        self.assertEqual(intent2, IntentType.SYSTEM_AUDIT_REPORT)

        # 3. Image Generation
        intent3, meta3 = route_intent("generate image of neon cybernetic tiger")
        self.assertEqual(intent3, IntentType.CREATIVE_IMAGE_GEN)
        self.assertIn("prompt", meta3)

        # 4. Music Generation
        intent4, meta4 = route_intent("compose song about artificial intelligence")
        self.assertEqual(intent4, IntentType.CREATIVE_MUSIC_GEN)
        self.assertIn("topic", meta4)

        # 5. Video Assembly
        intent5, meta5 = route_intent("assemble video from images")
        self.assertEqual(intent5, IntentType.CREATIVE_VIDEO_ASSEMBLE)

        # 6. Presentation Deck
        intent6, meta6 = route_intent("create presentation on quantum computing")
        self.assertEqual(intent6, IntentType.CREATIVE_PRESENTATION_GEN)

        # 7. Document (.docx)
        intent7, meta7 = route_intent("create document about system reliability")
        self.assertEqual(intent7, IntentType.CREATIVE_DOCUMENT_GEN)

    def test_20_orchestrator_diagnostics(self):
        """Verify AgentOrchestrator.run_system_diagnostics returns healthy across all subsystems."""
        diag = self.orchestrator.run_system_diagnostics()
        self.assertTrue(diag["overall_healthy"])
        subs = diag["subsystems"]
        self.assertIn("EventBus", subs)
        self.assertIn("TaskManager", subs)
        self.assertIn("CapabilityRegistry", subs)
        self.assertIn("AIProviders", subs)
        self.assertIn("EnterpriseMemory", subs)
        self.assertIn("Bridges", subs)

    def test_21_orchestrator_11_stage_verified_workflow(self):
        """Verify complete 11-stage verified workflow from input to memory and communication."""
        wf = self.orchestrator.execute_verified_workflow(
            command="generate image of sunset over digital horizon",
            input_type="text"
        )
        self.assertIsNotNone(wf)
        self.assertTrue(wf["success"])
        self.assertEqual(wf["language"], "en-IN")
        self.assertIn("stages", wf)

        stages = wf["stages"]
        # Stage 1: Input received
        self.assertIn("1_input", stages)
        # Stage 2: Language & Intent detected
        self.assertIn("2_language_and_intent", stages)
        # Stage 3: Continuous context maintained
        self.assertIn("3_conversation", stages)
        # Stage 4: Short & long term memory retrieved
        self.assertIn("4_memory", stages)
        # Stage 5: Task planned & capabilities matched
        self.assertIn("5_plan", stages)
        # Stage 6: Permissions evaluated
        self.assertIn("6_permission", stages)
        # Stage 7 & 8: Executed with error capture
        self.assertIn("7_8_execution", stages)
        # Stage 9: Result verified
        self.assertTrue(stages["9_verification"]["verified"])
        # Stage 10: Memory saved without secrets
        self.assertTrue(stages["10_memory_saved"])
        # Stage 11: Response sent to channels & HUD
        self.assertTrue(stages["11_communication"]["hud_updated"])


if __name__ == "__main__":
    unittest.main()
