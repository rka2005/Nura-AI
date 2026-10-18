"""
Test Suite for Neura AI Website Analyzer & Reporting System.
Verifies:
1. Website URL resolution from query & active browser window
2. HTML code checkup, security headers, tech stack, and feature inspection
3. Operational processes & workflow identification
4. Markdown & JSON report generation and disk persistence
5. Intent classification across all user trigger variations
6. CapabilityRegistry registration & execution
7. ProjectAnalyzer integration
8. End-to-end neura execution and response formatting
"""

import os
import json
import unittest
from unittest.mock import patch, MagicMock

from brain.intent_router import route_intent, IntentType
from brain.reliability.website_analyzer import WebsiteAnalyzer, get_website_analyzer
from brain.reliability.project_analyzer import ProjectAnalyzer
from brain.reliability.capability_registry import CapabilityRegistry
from brain.reliability.default_capabilities import register_all_capabilities


SAMPLE_MOCK_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Acme Portal - Fast & Secure Cloud Platform</title>
    <meta name="description" content="Acme Portal provides enterprise cloud automation and developer analytics.">
    <meta name="keywords" content="cloud, analytics, devops, security">
    <meta property="og:title" content="Acme Portal">
    <meta property="og:description" content="Cloud Automation Platform">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css">
    <script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script src="/_next/static/chunks/main.js"></script>
</head>
<body class="bg-gray-900 text-white flex flex-col justify-between">
    <header>
        <nav>
            <a href="/">Home</a>
            <a href="/features">Features</a>
            <a href="/pricing">Pricing</a>
            <a href="https://external-partner.com">Partner</a>
        </nav>
    </header>
    <main>
        <h1>Next-Gen Cloud Automation</h1>
        <p>Automate your cloud infrastructure with AI-driven pipelines.</p>
        
        <h2>Core Platform Features</h2>
        <p>Scale effortlessly across multi-cloud regions with zero downtime.</p>

        <!-- Search Form -->
        <form action="/search" method="GET">
            <input type="search" name="q" placeholder="Search documentation...">
            <button type="submit">Search</button>
        </form>

        <!-- Login Form -->
        <form action="/api/login" method="POST">
            <input type="email" name="email" placeholder="Work Email">
            <input type="password" name="password" placeholder="Password">
            <button type="submit">Sign In</button>
        </form>

        <!-- Media Content -->
        <img src="/assets/hero.png" alt="Cloud Architecture Hero">
        <img src="/assets/badge.png"> <!-- Missing alt -->
    </main>
    <footer>
        <p>&copy; 2026 Acme Corp. All rights reserved.</p>
    </footer>
</body>
</html>
"""


class TestWebsiteAnalyzerSystem(unittest.TestCase):
    def setUp(self):
        self.workspace = os.path.dirname(os.path.abspath(__file__))
        self.analyzer = WebsiteAnalyzer(workspace=self.workspace)

    # -------------------------------------------------------------
    # 1. Target URL Resolution Tests
    # -------------------------------------------------------------
    def test_01_resolve_explicit_url(self):
        url, domain = self.analyzer.resolve_website_target("analyze https://github.com/torvalds/linux and tell me full details")
        self.assertEqual(url, "https://github.com/torvalds/linux")
        self.assertEqual(domain, "github.com")

    def test_02_resolve_domain_without_scheme(self):
        url, domain = self.analyzer.resolve_website_target("analyze the website www.wikipedia.org and tell me its features")
        self.assertEqual(url, "https://www.wikipedia.org")
        self.assertIn("wikipedia.org", domain)

    def test_03_resolve_named_site(self):
        url, domain = self.analyzer.resolve_website_target("can you inspect github website")
        self.assertEqual(url, "https://github.com" )

    def test_04_resolve_from_active_browser_window(self):
        mock_win = {
            "is_browser": True,
            "title": "Quick Share - Brave",
            "url": "https://quickshare.google.com",
            "domain": "quickshare.google.com"
        }
        url, domain = self.analyzer.resolve_website_target("analyze this website", active_window_info=mock_win)
        self.assertEqual(url, "https://quickshare.google.com")

    def test_05_resolve_fallback_when_unspecified(self):
        mock_win = {"is_browser": False}
        url, domain = self.analyzer.resolve_website_target("tell me the details", active_window_info=mock_win)
        self.assertIsNone(url)

    # -------------------------------------------------------------
    # 2. HTML Code & Security Inspection Tests
    # -------------------------------------------------------------
    def test_06_inspect_html_and_tech_stack(self):
        headers = {
            "Content-Type": "text/html; charset=utf-8",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY"
        }
        inspection = self.analyzer.inspect_html_and_code(
            html=SAMPLE_MOCK_HTML,
            base_url="https://acme-portal.test",
            headers=headers
        )

        self.assertEqual(inspection["title"], "Acme Portal - Fast & Secure Cloud Platform")
        self.assertIn("enterprise cloud automation", inspection["meta_description"])
        self.assertTrue(inspection["viewport_configured"])

        # Tech stack verification
        self.assertIn("React", inspection["tech_stack"])
        self.assertIn("Next.js", inspection["tech_stack"])
        self.assertIn("Tailwind CSS", inspection["tech_stack"])

        # Headings
        self.assertIn("Next-Gen Cloud Automation", inspection["headings"]["h1"])
        self.assertIn("Core Platform Features", inspection["headings"]["h2"])

        # Forms
        form_purposes = [f["purpose"] for f in inspection["forms"]]
        self.assertIn("Search Bar", form_purposes)
        self.assertIn("Authentication (Login/Sign-up)", form_purposes)

        # Security checkup
        sec = inspection["security_checkup"]
        self.assertTrue(sec["https_active"])
        self.assertTrue(sec["hsts_header"])
        self.assertEqual(sec["x_frame_options"], "DENY")
        self.assertEqual(sec["x_content_type_options"], "nosniff")

        # Stats
        self.assertEqual(inspection["stats"]["images_count"], 2)
        self.assertEqual(inspection["stats"]["images_missing_alt"], 1)

    # -------------------------------------------------------------
    # 3. Operational Workflows & Processes Analysis
    # -------------------------------------------------------------
    def test_07_analyze_processes_and_workflows(self):
        headers = {"Strict-Transport-Security": "max-age=31536000"}
        inspection = self.analyzer.inspect_html_and_code(
            html=SAMPLE_MOCK_HTML,
            base_url="https://acme-portal.test",
            headers=headers
        )
        workflows = self.analyzer.analyze_processes_and_workflows(inspection)
        self.assertGreaterEqual(len(workflows), 3)

        process_names = [w["process"] for w in workflows]
        self.assertIn("Content Discovery & Navigation Flow", process_names)
        self.assertIn("User Account & Authentication Workflow", process_names)
        self.assertIn("Interactive Search & Query Processing", process_names)

    # -------------------------------------------------------------
    # 4. Report Generation and Persistence Tests
    # -------------------------------------------------------------
    def test_08_generate_and_save_report(self):
        headers = {"Strict-Transport-Security": "max-age=31536000"}
        fetch_res = {
            "success": True,
            "status_code": 200,
            "latency_ms": 142.5,
            "content_length_bytes": len(SAMPLE_MOCK_HTML),
            "html": SAMPLE_MOCK_HTML
        }
        inspection = self.analyzer.inspect_html_and_code(
            html=SAMPLE_MOCK_HTML,
            base_url="https://acme-portal.test",
            headers=headers
        )
        analysis = self.analyzer.synthesize_analysis(
            target_url="https://acme-portal.test",
            fetch_result=fetch_res,
            inspection=inspection
        )

        md_path, json_path = self.analyzer.generate_and_save_report(analysis)

        self.assertTrue(os.path.exists(md_path), "Markdown report must exist on disk")
        self.assertTrue(os.path.exists(json_path), "JSON report must exist on disk")

        # Verify Markdown content
        with open(md_path, "r", encoding="utf-8") as f:
            md_content = f.read()
            self.assertIn("Acme Portal", md_content)
            self.assertIn("Core Features", md_content)
            self.assertIn("Technology Stack", md_content)
            self.assertIn("Security Score", md_content)

        # Verify JSON content
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.assertEqual(data["domain"], "acme-portal.test")
            self.assertIn("React", data["tech_stack"])

    # -------------------------------------------------------------
    # 5. Intent Router Pattern Matching Tests
    # -------------------------------------------------------------
    def test_09_intent_router_website_analysis_variants(self):
        test_queries = [
            ("analyze this website", IntentType.WEBSITE_ANALYSIS),
            ("analyze the website https://github.com and tell me the full details", IntentType.WEBSITE_ANALYSIS),
            ("can you analyse this website and tell me its features", IntentType.WEBSITE_ANALYSIS),
            ("inspect that website checkup codes, analyze features and analyze all the processes", IntentType.WEBSITE_ANALYSIS),
            ("analyse the school website and show me tell me the results", IntentType.WEBSITE_ANALYSIS),
            ("website features of https://python.org", IntentType.WEBSITE_ANALYSIS),
            ("tell me the full details of this website", IntentType.WEBSITE_ANALYSIS),
            ("inspect website www.wikipedia.org", IntentType.WEBSITE_ANALYSIS),
            ("checkup codes and analyze features of this website", IntentType.WEBSITE_ANALYSIS)
        ]

        for query, expected_intent in test_queries:
            intent, meta = route_intent(query)
            self.assertEqual(intent, expected_intent, f"Query '{query}' should route to {expected_intent}, got {intent}")

    # -------------------------------------------------------------
    # 6. CapabilityRegistry & ProjectAnalyzer Integration
    # -------------------------------------------------------------
    def test_10_capability_registry_website_analysis(self):
        reg = CapabilityRegistry.get_instance()
        register_all_capabilities(reg, workspace=self.workspace)
        cap = reg.get("website_analysis")
        self.assertIsNotNone(cap, "website_analysis capability must be registered")
        self.assertEqual(cap.category, "diagnostic")
        self.assertIn("analyze_website", cap.supported_operations)

    def test_11_project_analyzer_delegation(self):
        proj_analyzer = ProjectAnalyzer(workspace=self.workspace)
        with patch.object(self.analyzer, "analyze_website", return_value={"success": True, "domain": "mock.test"}) as mock_aw:
            with patch("brain.reliability.website_analyzer.get_website_analyzer", return_value=self.analyzer):
                res = proj_analyzer.analyze_website("https://mock.test")
                self.assertTrue(res["success"])
                mock_aw.assert_called_once()

    # -------------------------------------------------------------
    # 7. End-to-End Mocked Website Analysis Execution
    # -------------------------------------------------------------
    def test_12_end_to_end_analyze_website_workflow(self):
        fetch_mock = {
            "success": True,
            "url": "https://quickshare.google.com",
            "final_url": "https://quickshare.google.com",
            "status_code": 200,
            "latency_ms": 88.0,
            "content_length_bytes": len(SAMPLE_MOCK_HTML),
            "headers": {"server": "Google Frontend", "strict-transport-security": "max-age=31536000"},
            "html": SAMPLE_MOCK_HTML
        }

        with patch.object(self.analyzer, "fetch_website", return_value=fetch_mock):
            res = self.analyzer.analyze_website(target="https://quickshare.google.com")

            self.assertTrue(res["success"])
            self.assertEqual(res["domain"], "quickshare.google.com")
            self.assertIn("completed the analysis of quickshare.google.com", res["spoken_summary"])
            self.assertIn("Website Analysis & Architecture Report", res["frontend_card"])
            self.assertTrue(os.path.exists(res["json_path"]))

    def test_13_subdomain_resolution_preserves_full_domain(self):
        """Verifies that subdomains like qshareio.vercel.app are never truncated to vercel.app."""
        url, domain = self.analyzer.resolve_website_target("analyze qshareio.vercel.app website and tell me all the features")
        self.assertEqual(url, "https://qshareio.vercel.app")
        self.assertEqual(domain, "qshareio.vercel.app")

        url2, domain2 = self.analyzer.resolve_website_target("inspect api.dev.company.co.uk/v1/health")
        self.assertEqual(url2, "https://api.dev.company.co.uk/v1/health")
        self.assertEqual(domain2, "api.dev.company.co.uk/v1/health")

    def test_14_spoken_domain_syntax_normalization(self):
        """Verifies that speech-to-text phrases like 'qcr io' or 'qshareio dot vercel dot app' are normalized."""
        url, domain = self.analyzer.resolve_website_target("analyse qcr io website")
        self.assertEqual(url, "https://qcr.io")
        self.assertEqual(domain, "qcr.io")

        url2, domain2 = self.analyzer.resolve_website_target("analyze qshareio dot vercel dot app website")
        self.assertEqual(url2, "https://qshareio.vercel.app")
        self.assertEqual(domain2, "qshareio.vercel.app")

    def test_15_screen_vision_website_inspection_flow(self):
        """Verifies that inspect_website_from_screen captures on-screen elements and fuses them into the audit report."""
        mock_browser = {
            "is_browser": True,
            "title": "Quick Share - Brave",
            "app": "Brave Browser",
            "window": MagicMock(),
            "is_foreground": True
        }
        mock_screen_ctx = {
            "window_title": "Quick Share - Brave",
            "application": "Brave Browser",
            "elements": [
                {"text": "Quick Share - Brave", "semantic_type": "title"},
                {"text": "qshareio.vercel.app", "semantic_type": "text"},
                {"text": "ENTER SHARE CODE...", "semantic_type": "input"},
                {"text": "Generate Code", "semantic_type": "button"},
                {"text": "Paste text snippet here..", "semantic_type": "input"}
            ]
        }

        mock_fetch = {
            "success": True,
            "url": "https://qshareio.vercel.app",
            "final_url": "https://qshareio.vercel.app",
            "status_code": 200,
            "latency_ms": 120.0,
            "content_length_bytes": len(SAMPLE_MOCK_HTML),
            "headers": {"content-type": "text/html; charset=utf-8"},
            "html": SAMPLE_MOCK_HTML
        }

        with patch.object(self.analyzer, "_detect_active_browser_window", return_value=mock_browser):
            with patch("brain.screen_vision.ScreenVision.analyze_screen", return_value=mock_screen_ctx):
                with patch.object(self.analyzer, "fetch_website", return_value=mock_fetch):
                    res = self.analyzer.inspect_website_from_screen(query="analyze this website")

                    self.assertTrue(res["success"])
                    self.assertEqual(res["domain"], "qshareio.vercel.app")
                    self.assertIn("Brave Browser", res["spoken_summary"])
                    self.assertIn("Screen Vision", res["frontend_card"])
                    self.assertIsNotNone(res.get("screen_inspection"))
                    self.assertEqual(res["screen_inspection"]["browser_app"], "Brave Browser")
                    self.assertIn("Generate Code", res["screen_inspection"]["buttons"])
                    self.assertTrue(os.path.exists(res["markdown_path"]))

    def test_16_intent_router_subdomain_and_referential_queries(self):
        """Verifies intent routing extracts full subdomains and handles referential phrases."""
        intent1, meta1 = route_intent("analyze qshareio.vercel.app website and tell me all the features")
        self.assertEqual(intent1, IntentType.WEBSITE_ANALYSIS)
        self.assertEqual(meta1["target"], "qshareio.vercel.app")

        intent2, meta2 = route_intent("this website and tell me all the features")
        self.assertEqual(intent2, IntentType.WEBSITE_ANALYSIS)
        self.assertEqual(meta2["target"], "this website")

        intent3, meta3 = route_intent("analyse qcr io website")
        self.assertEqual(intent3, IntentType.WEBSITE_ANALYSIS)
        self.assertEqual(meta3["target"], "qcr.io")

    def test_17_build_detailed_feature_breakdown(self):
        """Verifies that features are decomposed into Name, Purpose, Usage, and How It Works."""
        features = [
            "Instant Code Generation & File Sharing",
            "Authentication (Login/Sign-up)",
            "Contact & User Communication Flow",
            "Interactive Search & Query Processing",
            "Mobile-Responsive Viewport Layout",
            "AI Autonomous Code Formatter"
        ]
        breakdown = self.analyzer.build_detailed_feature_breakdown(features)
        self.assertGreaterEqual(len(breakdown), 5)
        for item in breakdown:
            self.assertIn("name", item)
            self.assertIn("purpose", item)
            self.assertIn("usage", item)
            self.assertIn("how_it_works", item)
            self.assertTrue(len(item["purpose"]) > 10)
            self.assertTrue(len(item["usage"]) > 10)
            self.assertTrue(len(item["how_it_works"]) > 10)

    def test_18_report_generation_with_detailed_features(self):
        """Verifies Markdown and JSON reports preserve detailed feature architecture."""
        inspection = self.analyzer.inspect_html_and_code(
            html=SAMPLE_MOCK_HTML,
            base_url="https://acme-portal.test",
            headers={"Server": "nginx"}
        )
        fetch_result = {
            "success": True,
            "url": "https://acme-portal.test",
            "final_url": "https://acme-portal.test",
            "status_code": 200,
            "latency_ms": 45.0,
            "content_length_bytes": len(SAMPLE_MOCK_HTML),
            "headers": {},
            "html": SAMPLE_MOCK_HTML
        }
        analysis = self.analyzer.synthesize_analysis(
            target_url="https://acme-portal.test",
            fetch_result=fetch_result,
            inspection=inspection
        )
        self.assertIn("detailed_features", analysis)
        self.assertGreater(len(analysis["detailed_features"]), 0)

        md_path, json_path = self.analyzer.generate_and_save_report(analysis)
        self.assertTrue(os.path.exists(md_path))
        self.assertTrue(os.path.exists(json_path))

        with open(md_path, "r", encoding="utf-8") as f:
            md_text = f.read()
            self.assertIn("## 2. Core Features & Architecture (Purpose, Usage & How It Works)", md_text)
            self.assertIn("- **Purpose:**", md_text)
            self.assertIn("- **Usage:**", md_text)
            self.assertIn("- **How It Works:**", md_text)

        with open(json_path, "r", encoding="utf-8") as jf:
            loaded_json = json.load(jf)
            self.assertIn("detailed_features", loaded_json)
            self.assertEqual(len(loaded_json["detailed_features"]), len(analysis["detailed_features"]))

    def test_19_answer_website_question_security_issues(self):
        """Verifies answer_website_question provides detailed security posture, vulnerabilities, and fixes."""
        # Create an audit in memory
        analysis = {
            "domain": "test-vulnerable-app.com",
            "target_url": "https://test-vulnerable-app.com",
            "security_score": 50,
            "security_rating": "Good",
            "security_checkup": {
                "https_active": True,
                "hsts_header": True,
                "content_security_policy": False,
                "x_frame_options": "Missing",
                "x_content_type_options": "Missing",
                "secure_forms": True
            },
            "tech_stack": ["React", "Cloudflare"],
            "key_features": ["Instant Code Generation & File Sharing"],
            "detailed_features": [
                {
                    "name": "Instant Code Generation & File Sharing",
                    "purpose": "Temporary file transfer without accounts.",
                    "usage": "Drag & drop files then click Generate Code.",
                    "how_it_works": "Encrypts payload and pushes to cloud cache."
                }
            ],
            "workflows": [],
            "stats": {},
            "headings_sample": {},
            "analyzed_at": "2026-10-16T19:00:00"
        }
        self.analyzer.latest_analysis = analysis

        res = self.analyzer.answer_website_question(
            query="what the security issues you get",
            question_type="security_issues"
        )
        self.assertTrue(res["success"])
        self.assertEqual(res["question_type"], "security_issues")
        self.assertEqual(res["domain"], "test-vulnerable-app.com")
        self.assertGreaterEqual(res["issues_count"], 2)

        # Check issues include missing CSP and X-Frame-Options
        issue_titles = [i["title"] for i in res["issues"]]
        self.assertTrue(any("Content-Security-Policy" in t for t in issue_titles))
        self.assertTrue(any("X-Frame-Options" in t for t in issue_titles))

        # Check spoken and HUD card
        self.assertIn("Content-Security-Policy", res["spoken_summary"])
        self.assertIn("Clickjacking", res["frontend_card"])
        self.assertIn("Remediation", res["frontend_card"])

    def test_20_answer_website_question_features_deep_dive(self):
        """Verifies answer_website_question provides Purpose, Usage, and How It Works."""
        analysis = {
            "domain": "qshareio.vercel.app",
            "target_url": "https://qshareio.vercel.app",
            "category": "Web Application",
            "key_features": ["Instant Code Generation & File Sharing"],
            "detailed_features": [
                {
                    "name": "Instant Code Generation & File Sharing",
                    "purpose": "Enables rapid, friction-free sharing of text snippets and files across devices.",
                    "usage": "Paste code snippet into the staging box and click Generate Code.",
                    "how_it_works": "Encrypts payload and uploads to ephemeral storage with an automated TTL token."
                }
            ],
            "security_score": 50,
            "security_rating": "Good",
            "security_checkup": {"https_active": True},
            "tech_stack": ["React"],
            "workflows": [],
            "stats": {},
            "headings_sample": {}
        }
        self.analyzer.latest_analysis = analysis

        res = self.analyzer.answer_website_question(
            query="tell me the features, usage, purpose and how it works",
            question_type="features_deep_dive"
        )
        self.assertTrue(res["success"])
        self.assertEqual(res["question_type"], "features_deep_dive")
        self.assertIn("Instant Code Generation & File Sharing", res["spoken_summary"])
        self.assertIn("Purpose", res["frontend_card"])
        self.assertIn("Usage", res["frontend_card"])
        self.assertIn("How It Works", res["frontend_card"])

    def test_21_intent_router_security_and_feature_qa(self):
        """Verifies intent router classifies user questions into WEBSITE_ANALYSIS with correct Q&A metadata."""
        # 1. Exact user question from prompt: "what the security issues you get"
        intent1, meta1 = route_intent("what the security issues you get")
        self.assertEqual(intent1, IntentType.WEBSITE_ANALYSIS)
        self.assertTrue(meta1.get("is_qa"))
        self.assertEqual(meta1.get("question_type"), "security_issues")

        # 2. Variant: "what security issues did you find on this website"
        intent2, meta2 = route_intent("what security issues did you find on this website")
        self.assertEqual(intent2, IntentType.WEBSITE_ANALYSIS)
        self.assertTrue(meta2.get("is_qa"))
        self.assertEqual(meta2.get("question_type"), "security_issues")

        # 3. Variant: "is this website secure"
        intent3, meta3 = route_intent("is this website secure")
        self.assertEqual(intent3, IntentType.WEBSITE_ANALYSIS)
        self.assertTrue(meta3.get("is_qa"))
        self.assertEqual(meta3.get("question_type"), "security_issues")

        # 4. Features deep dive: "tell me the features, usage, purpose and how it works"
        intent4, meta4 = route_intent("tell me the features, usage, purpose and how it works")
        self.assertEqual(intent4, IntentType.WEBSITE_ANALYSIS)
        self.assertTrue(meta4.get("is_qa"))
        self.assertEqual(meta4.get("question_type"), "features_deep_dive")

        # 5. How does this website work
        intent5, meta5 = route_intent("how does this website work")
        self.assertEqual(intent5, IntentType.WEBSITE_ANALYSIS)
        self.assertTrue(meta5.get("is_qa"))
        self.assertEqual(meta5.get("question_type"), "features_deep_dive")

    def test_22_capability_registry_answer_question(self):
        """Verifies CapabilityRegistry dispatches answer_website_question when is_qa or question_type is given."""
        reg = CapabilityRegistry()
        register_all_capabilities(reg, workspace=self.workspace)
        cap = reg.get("website_analysis")
        self.assertIn("answer_website_question", cap.supported_operations)

        # Mock latest analysis
        self.analyzer.latest_analysis = {
            "domain": "test-sec.com",
            "target_url": "https://test-sec.com",
            "security_score": 75,
            "security_rating": "Good",
            "security_checkup": {"https_active": True, "hsts_header": True, "content_security_policy": False},
            "tech_stack": ["Next.js"],
            "key_features": ["Interactive Search"],
            "detailed_features": []
        }
        res = cap.handler(query="what the security issues you get", is_qa=True, question_type="security_issues")
        self.assertTrue(res.get("success"))
        self.assertEqual(res.get("question_type"), "security_issues")

    def test_23_answer_website_question_active_screen_detection(self):
        """
        Verifies that when user asks for security issues of the website currently on screen,
        it inspects and analyzes the currently open browser (e.g. cron-job.org) rather than
        relying on a stale cached report (e.g. qshareio).
        """
        # 1. Stale prior audit of qshareio in memory
        self.analyzer.latest_analysis = {
            "domain": "qshareio.vercel.app",
            "target_url": "https://qshareio.vercel.app",
            "security_score": 50,
            "security_rating": "Good",
            "security_checkup": {
                "https_active": True,
                "hsts_header": True,
                "content_security_policy": False,
                "x_frame_options": "Missing",
                "x_content_type_options": "Missing"
            },
            "tech_stack": ["Cloudflare"],
            "key_features": ["General Form"],
            "detailed_features": []
        }

        # 2. Mock active browser on screen viewing cron-job.org
        mock_browser = {
            "is_browser": True,
            "title": "cron-job.org - Free Web Cron Jobs - Brave",
            "app": "Brave Browser",
            "is_foreground": True
        }

        fresh_cron_analysis = {
            "domain": "cron-job.org",
            "target_url": "https://cron-job.org",
            "security_score": 30,
            "security_rating": "Moderate/Action Required",
            "security_checkup": {
                "https_active": True,
                "hsts_header": False,
                "content_security_policy": False,
                "x_frame_options": "Missing",
                "x_content_type_options": "Missing"
            },
            "tech_stack": ["Next.js", "Cloudflare"],
            "key_features": ["Mobile-Responsive Viewport Layout"],
            "detailed_features": []
        }

        with unittest.mock.patch.object(self.analyzer, "_detect_active_browser_window", return_value=mock_browser), \
             unittest.mock.patch.object(self.analyzer, "inspect_website_from_screen", return_value={"success": True, "analysis": fresh_cron_analysis}):
            
            res = self.analyzer.answer_website_question(
                query="check or tell me the security issues of the website currently on my screen or of this website",
                target="this website",
                question_type="security_issues"
            )

            # Must analyze the website on screen (cron-job.org), NOT qshareio!
            self.assertTrue(res["success"])
            self.assertEqual(res["domain"], "cron-job.org")
            self.assertIn("cron-job.org", res["spoken_summary"])
            self.assertNotIn("qshareio", res["spoken_summary"])
            self.assertEqual(res["security_score"], 30)

        # 3. Verify when NO browser is open on screen, it informs the user to open a browser rather than returning stale qshareio
        with unittest.mock.patch.object(self.analyzer, "_detect_active_browser_window", return_value={"is_browser": False}):
            res_nobrowser = self.analyzer.answer_website_question(
                query="check the security issues of the website currently on my screen",
                target="this website",
                question_type="security_issues"
            )
            self.assertFalse(res_nobrowser["success"])
            self.assertIn("could not find an open browser window", res_nobrowser["spoken_summary"])
            self.assertNotIn("qshareio", res_nobrowser["spoken_summary"])

    def test_24_intent_router_screen_security_queries(self):
        """Verifies intent routing accurately captures screen and website security intent patterns."""
        queries = [
            "check or tell me the security issues of the website currently on my screen or of this website",
            "check the security issues of these website currently on my screen",
            "tell me the security issues of the website currently on my screen",
            "check the security issues of this website",
            "tell me the security issues of this website"
        ]
        for q in queries:
            intent, meta = route_intent(q)
            self.assertEqual(intent, IntentType.WEBSITE_ANALYSIS, f"Failed intent for: {q}")
            self.assertTrue(meta.get("is_qa"), f"Failed is_qa for: {q}")
            self.assertEqual(meta.get("question_type"), "security_issues", f"Failed question_type for: {q}")
            self.assertTrue(meta.get("from_screen"), f"Failed from_screen for: {q}")


if __name__ == "__main__":
    unittest.main()
