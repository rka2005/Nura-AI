# ⚡ NEURA AI // Next-Gen Cognitive Desktop Assistant & Sci-Fi HUD

<div align="center">

![Neura AI Banner](https://img.shields.io/badge/NEURA_AI-COGNITIVE_CORE_v3.5-00e5ff?style=for-the-badge&logo=probot&logoColor=white)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/GUI-Pygame_2.6-green?style=flat-square&logo=python)](https://www.pygame.org/)
[![OpenCV](https://img.shields.io/badge/Vision-YuNet%20%2B%20SFace-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![Gemini GenAI](https://img.shields.io/badge/AI_Engine-Gemini_2.0_%2B_GenAI_Nano_Banana-8E75B2?style=flat-square&logo=google)](https://ai.google.dev/)
[![Groq](https://img.shields.io/badge/Fast_LLM-Groq_API-F55036?style=flat-square)](https://groq.com/)
[![Platform](https://img.shields.io/badge/Platform-Windows_10%2F11-0078D6?style=flat-square&logo=windows)](https://microsoft.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Architecture: Multi-Agent](https://img.shields.io/badge/Architecture-11--Stage_Verified_Orchestration-00e5ff?style=flat-square)](brain/agents/)
[![3D Office](https://img.shields.io/badge/Visualizer-3D_Agent_Office-FF6B6B?style=flat-square)](frontend.py)
[![Voice TTS](https://img.shields.io/badge/Voice_TTS-Sarvam_AI_Bulbul_v4-FF9933?style=flat-square)](neura.py)
[![Market Intel](https://img.shields.io/badge/Analytics-Live_Stock_Intelligence-00E5FF?style=flat-square)](brain/reliability/stock_analyzer.py)
[![Web Audit](https://img.shields.io/badge/Security-Website_Architecture_Audit-34D399?style=flat-square)](brain/reliability/website_analyzer.py)

<p align="center">
  <strong>An intelligent personal AI companion, multi-agent cognitive orchestrator, and cybernetic desktop HUD featuring 11-stage verified workflows, Google GenAI Image & Poster Studio with auto-display, real-time Live Stock & Equity Intelligence, deep Website Architecture & Security Inspection with Screen Vision, Biometric Face Tracking (YuNet + SFace), 3D Virtual Agent Office in Neura Optics, Sarvam AI neural speech, intelligent alert offset engines, and native Windows OS automation.</strong>
</p>

[Key Features](#-key-features) • [Image & Poster Studio](#-google-genai-image--poster-generation-studio) • [Live Stock Intelligence](#-live-stock--market-intelligence-subsystem) • [Website Architecture & Security](#-website-architecture-feature--security-analyzer) • [11-Stage Reliability Workflow](#-11-stage-verified-reliability--orchestration-workflow) • [Screen Vision](#-screen-vision--desktop-automation-subsystem) • [Architecture](#-architecture) • [UI & HUD Showcase](#-ui--hud-showcase) • [Directory Structure](#-project-directory-structure) • [Installation & Setup](#-installation--setup) • [Command Cheatsheet](#-command-cheatsheet) • [Contact](#-developer--contact)

---

</div>

## 🌌 Overview

**Neura AI** is a state-of-the-art multimodal desktop companion and cognitive automation system engineered by **Rohit Kumar Adak**. Built with a deep focus on sci-fi aesthetics, conversational intelligence, facial biometrics, and native operating system agency, Neura bridges high-speed LLM reasoning (via **Google Gemini 2.0 Flash**, **Groq**, and **Google GenAI**) with direct screen vision, live telemetry, and an audio-reactive cybernetic HUD.

Neura features an **11-stage verified execution workflow** coordinated by an autonomous multi-agent hierarchy (`AgentOrchestrator`, `ProjectAgent`, `ScreenAgent`, `MonitorAgent`, `SkillAgent`, and `ContextMemoryAgent`). The system provides deep autonomous capabilities including:
- **Google GenAI Image & Poster Studio**: Natural language image and poster generation powered by `gemini-nano-banana-2.1` using dedicated `gemini_image_api_key`, with automatic verbal completion alerts, HUD cards, and instant native screen display.
- **Live Stock & Market Intelligence**: Background real-time equity lookup, localized default country inferences, technical momentum, and persistent audit reports.
- **Website Architecture & Security Inspection**: Complete visual DOM analysis, screen perception, subdomain-preserving inspection, module-level Purpose/Usage/How-It-Works breakdown, and interactive security Q&A.
- **Biometric Face Recognition**: Dual-model ONNX vision pipeline powered by **YuNet** and **SFace** with interactive conversational enrollment.
- **3D Virtual Agent Office**: An isometric cybernetic facility inside Neura Optics visualizing autonomous agent movements and task states in real time.
- **Intelligent Relative Alert Offset Engine**: Math loophole resolution for complex relative scheduling.

---

## ⚡ Key Features

### 🎨 1. Google GenAI Image & Poster Generation Studio (`brain/creative/image_engine.py`)
- **Direct Google GenAI Integration**: Utilizes the modern `google.genai` Client interaction architecture (`gemini-nano-banana-2.1`) to synthesize high-resolution imagery and artistic compositions from natural language.
- **Dedicated Image API Key (`gemini_image_api_key`)**: Supports isolated API key configuration in `.env` to prevent rate-limit contention with primary conversational intelligence keys.
- **Dual Visual Formats (Images & Posters)**: Differentiates between horizontal illustrations and vertical, cinematic typographic posters (*"generate an image of..."* vs. *"generate poster of..."*).
- **Instant Auto-Notification**: Proactively announces completion via Sarvam AI neural voice (*"Sir, your poster of 'Cyberpunk City' is ready. Displaying it on your screen now."*) and dispatches an interactive HUD card.
- **Instant Native Auto-Display**: Automatically displays the generated graphic on the user's active monitor using native Windows image handlers (`os.startfile`).
- **Standardized Root & Archive Output**: Writes immediately to `generated_image.png` (and `generated_poster.png` for posters) while archiving high-resolution timestamped copies in `images/generated/`.
- **100% Reliable Offline Fallback**: Features an aesthetic Pillow rendering engine with radial neon gradients, framing, and typography guaranteeing zero-crash operation even during network disconnects.

### 📈 2. Live Stock & Market Intelligence Subsystem (`brain/reliability/stock_analyzer.py`)
- **Silent Background Market Surveillance**: Silently inspects equities, indices, and currency pairs without interrupting active user workflows (*"provide live stock report of Apple"*, *"analyze live stock"*).
- **Intelligent Country-Aware Fallback**: Automatically discovers the user's geographical location and falls back to leading national benchmark titans (e.g. India $\rightarrow$ Reliance Industries & TCS; US $\rightarrow$ Apple & Microsoft; UK $\rightarrow$ AstraZeneca & Shell) when no company is specified.
- **Comprehensive Technical & Sentiment Analysis**: Calculates percentage change, session range health, day highs/lows, 52-week position, volume liquidity status, algorithmic trading signals (`BULLISH ACCUMULATION`, `NEUTRAL CONSOLIDATION`, `BEARISH DISTRIBUTION`), and sentiment scores.
- **Dual Communication Delivery**: Speaks a natural, conversational executive summary while simultaneously pushing an interactive HUD telemetry card.
- **Persistent Timestamped Audit Archival**: Persists full machine-readable JSON and human-readable Markdown reports to both `stock_reports/` and `audit_reports/`.

### 🌐 3. Website Architecture, Code & Security Analyzer (`brain/reliability/website_analyzer.py`)
- **Full Website Inspection & Code Checkup**: Analyzes external URLs or active on-screen web pages (*"analyze this website"*, *"analyze the website example.com and tell me all features"*).
- **Subdomain-Preserving Normalization**: Robust domain parser that protects multi-part subdomains (e.g. `qshareio.vercel.app` is preserved and not truncated to `vercel.app`).
- **Screen Access & Active Browser Detection**: Automatically detects foreground browser tabs (`detect_target_from_screen`) and fuses visual Screen Vision OCR with live DOM metadata.
- **Structured Feature Specifications**: Automatically breaks down detected web capabilities into **Purpose**, **Usage Instructions**, and **How It Works** architectural logic.
- **Interactive Security & Vulnerability Q&A**: Answers specific interactive inquiries (*"what are the security issues you found?"*, *"is this website safe?"*) assessing transport security (HTTPS), Content Security Policy (CSP), clickjacking defenses (X-Frame-Options), MIME-sniffing protections, and overall security score (0–100).
- **Automated Audit Reporting**: Persists comprehensive security audit documentation into `audit_reports/`.

### 🛡️ 4. 11-Stage Verified Reliability Framework (`brain/reliability/`)
- **End-to-End Execution Pipeline**: Guarantees that every typed or spoken command passes through all 11 stages of verification before claiming success.
- **13 Specialized Enterprise Subsystems**: `CapabilityRegistry`, `TaskPlanner`, `AIProviderDiscovery`, `ProviderRouter`, `SafeToolExecutor`, `PluginBuilder`, `PermissionManager`, `FallbackManager`, `CommunicationManager`, `ConversationManager`, `EnterpriseMemory`, `ProjectAnalyzer`, and `AuditReporter`.
- **Dual-Tier Memory Protocol (80% Similarity Rule)**: Dynamically evaluates incoming command intent against stored historical contexts in `.agents/context_memory/`, promoting optimal patterns to `fixed_memory.json` and demoting obsolete approaches to `temporary_memory.json`.

### 👁️ 5. Deep Biometric Vision & Facial Recognition (YuNet + SFace)
- **High-Speed Face Detection (YuNet)**: Real-time, lightweight ONNX detection yielding multi-face bounding boxes, confidence scores, and facial landmark coordinates.
- **Deep Feature Embedding (SFace)**: 128-dimensional L2-normalized embeddings mapped with cosine similarity thresholds for high-accuracy biometric verification.
- **Visual Identity Authentication & HUD Tagging**: Instant owner verification (*"Welcome back, Sir!"*), enrolled guest greeting, and mirrored camera optics with dynamic biometric targeting reticles.
- **Autonomous Real-Time Learning**: When an unknown face enters the camera frame, Neura initiates an interactive conversational enrollment (*"Hello! Can you tell me your name?"*), automatically captures 5 multi-frame embeddings, writes an image snapshot, and registers them into the database.
- **Known-Face Prioritization**: Suppresses name prompts and prioritizes greetings if a known person is visible alongside an unknown visitor.
- **Anonymous Fallback**: Seamlessly registers reluctant guests as **`Anonymous 1`**, **`Anonymous 2`**, etc., with persistent photos and embeddings.

### 🏢 6. 3D Virtual Agent Office in Neura Optics
- **In-Place Optics Viewport Switcher**: Directly renders within the **Neura Optics** camera panel at the top-right of the HUD without altering the central sphere or audio spectrum.
- **Office Geometry & Departments**: Central Hall / Common Lounge, QA Lab, Vision Lab, Ops Center, and Tool Bay.
- **Dynamic Movement & Work Animation**: Agents physically navigate along glowing isometric power conduits from the Central Hall to their department workstations when tasks are assigned (`IDLE` $\leftrightarrow$ `BUSY`), displaying floating status beacons, bobbing animations, and particle spark effects while working.
- **Dual Voice & GUI Toggles**: Open and close via voice (*"show 3d office"*, *"close visualization"*) or interactive HUD buttons.

### ⏰ 7. Intelligent Alert, Alarm & Loophole Offset Subsystem (`brain/alert_service.py`)
- **Natural Language Relative Offset Engine**: Calculates relative time offsets (e.g. *"I have a meeting after 5 minutes, alert me 2 minutes before"* $\rightarrow$ triggers in $3$ minutes).
- **Context-Aware Spoken Announcements**: Articulates why the alert was scheduled with polite, humanized spoken reminders.
- **Multi-Sensor Alert Delivery**: Pulsing Windows `winsound.Beep` chime sequence, Sarvam AI neural speech, Windows desktop toast, and chat bridge logging.
- **Persistent Daemon**: 0.5s background thread managing persistent alerts in `memory/alerts.json`.

---

## 🎨 Google GenAI Image & Poster Generation Studio

Neura's creative visual engine (`brain/creative/image_engine.py`) provides state-of-the-art visual generation powered by Google GenAI:

```
User Prompt ("generate poster of Cyberpunk AI" / "generate an image of a nano banana dish")
                               │
                               ▼
Intent Router (CREATIVE_IMAGE_GEN) ──► Extracts Prompt & Artifact Type ("image" vs "poster")
                               │
                               ▼
     Announces Start: "Generating your poster for '...', Sir. Please give me a moment."
                               │
                               ▼
              Retrieve API Key (gemini_image_api_key)
                               │
               ┌───────────────┴───────────────┐
               ▼                               ▼
    [Google GenAI Available]         [Offline / Fallback]
  from google import genai           Local High-Resolution
  client = genai.Client()            Aesthetic Pillow Engine
  interaction = client.interactions. (Radial gradients, framing,
    create(model="gemini-nano-banana- typography, neon badges)
    2.1", input=prompt)                        │
  base64.b64decode(...)                        │
               │                               │
               └───────────────┬───────────────┘
                               │
                               ▼
                   Write Output Files to Disk:
           • generated_image.png (and generated_poster.png)
           • images/generated/{type}_{timestamp}.png
                               │
                               ▼
               Auto-Notify User upon Completion:
     • Spoken Voice: "Sir, your poster of '...' is ready. Displaying it now."
     • Interactive HUD Card: Dispatched to Frontend Chat Feed
                               │
                               ▼
                  Native Auto-Display on Screen:
            os.startfile(out_path) ──► Pops Image Viewer
```

### Supported Commands
- *"generate an image of a cybernetic tiger in a futuristic neon Tokyo"*
- *"generate poster of interstellar space exploration with retro typography"*
- *"create a poster of artificial intelligence revolution"*
- *"make a poster of vintage racing cars"*
- *"generate picture of a nano banana dish in a fancy restaurant with a Gemini theme"*

---

## 📈 Live Stock & Market Intelligence Subsystem

Neura includes a background financial market intelligence engine (`brain/reliability/stock_analyzer.py`) that operates autonomously:

```
User Request: "tell me live stock report of Apple" / "analyze the live stock"
                               │
                               ▼
              Target Company Provided in Query?
                               │
               ┌───────────────┴───────────────┐
               ▼                               ▼
             [YES]                            [NO]
        Analyze Target              Detect User Country via IP
      (e.g., Apple / AAPL)          (e.g., India ──► Reliance, TCS;
                                     US ──► Apple, Microsoft)
                               │
                               ▼
      Background Fetch: Live Real-Time Telemetry & Yahoo Finance API
                               │
                               ▼
      Quantitative Market Analytics:
      • Current Price & Intraday Point/Percentage Change
      • Day Range & 52-Week Range Position
      • Trading Volume & Liquidity Status
      • Technical Momentum & Algorithmic Signal
      • Market Sentiment Score (-100 to +100)
                               │
                               ▼
         ┌─────────────────────┴─────────────────────┐
         ▼                                           ▼
Spoken Summary (Voice)                   Interactive HUD Card
"Sir, Apple is trading at                • Live Stock Telemetry
$242.50, up 1.8% today with              • Technical Momentum
Bullish Accumulation..."                 • Sentiment Gauge
         │                                           │
         └─────────────────────┬─────────────────────┘
                               │
                               ▼
           Persist Full Reports with Timestamp:
       • stock_reports/stock_report_AAPL_{timestamp}.md
       • stock_reports/stock_report_AAPL_{timestamp}.json
       • audit_reports/audit_stock_AAPL_{timestamp}.md
```

---

## 🌐 Website Architecture, Feature & Security Analyzer

Neura's web intelligence engine (`brain/reliability/website_analyzer.py`) evaluates web applications via screen vision and DOM analysis:

| Evaluation Vector | Metrics Analyzed |
| :--- | :--- |
| **Domain & Subdomain** | Preserves full multi-level domains (e.g. `qshareio.vercel.app`) without root truncation. |
| **Screen Perception** | Detects active browser window, captures visible screen regions, and fuses OCR text with DOM. |
| **Tech Stack Fingerprinting** | Identifies frontend frameworks (React, Next.js, Vue, Tailwind CSS, Cloudflare, etc.). |
| **Structured Feature Breakdown** | Categorizes web components into **Purpose**, **Usage**, and **How It Works**. |
| **Security Score & Vulnerabilities** | Evaluates HTTPS, Content-Security-Policy (CSP), X-Frame-Options (clickjacking), and MIME-sniffing protection. |
| **Interactive Q&A Intelligence** | Answers follow-up user questions (*"what security issues did you find?"*, *"how does this website work?"*). |
| **Audit Persistence** | Compiles full markdown and JSON reports saved in `audit_reports/`. |

---

## 🛡️ 11-Stage Verified Reliability & Orchestration Workflow

Neura executes tasks across an 11-stage verified pipeline (`brain/agents/orchestrator.py`):

```mermaid
flowchart TD
    S1["1. Receive Input<br/>(Voice & Text Bridge)"] --> S2["2. Detect Language & Intent<br/>(VoiceMultilingual & IntentRouter)"]
    S2 --> S3["3. Continuous Context<br/>(ConversationManager)"]
    S3 --> S4["4. Dual-Tier Memory Search<br/>(EnterpriseMemory & 80% Rule)"]
    S4 --> S5["5. Task Planning<br/>(TaskPlanner & DAG Validation)"]
    S5 --> S6["6. Permission Guard<br/>(PermissionManager & Shell Approval)"]
    S6 --> S7["7. Safe Execution<br/>(SafeToolExecutor & Timeouts)"]
    S7 --> S8["8. Telemetry & Telemetry Logs<br/>(AuditReporter & Error Tracking)"]
    S8 --> S9["9. Result Verification<br/>(Success Criteria & Output Checks)"]
    S9 --> S10["10. Safe Memory Archival<br/>(No Secrets & Entity Memory)"]
    S10 --> S11["11. Multimodal Response<br/>(Sarvam AI Voice & Pygame HUD Card)"]
```

---

## 🖥️ Screen Vision & Desktop Automation Subsystem

Neura's **Screen Vision engine** (`brain/screen_vision.py`) equips the assistant with full visual perception of the desktop without hardcoded coordinates:

```
Screen Capture (Pillow/ImageGrab)
             │
             ▼
DPI Coordinate Scaling (Physical Screenshot Space ──► Logical Mouse Space)
             │
             ▼
Dual OCR Extraction (Windows Media OCR / PyTesseract Fallback)
             │
             ▼
Spatial Grouping & Semantic Layout Classification (Google Search & YouTube)
             │
             ▼
Precision Title Scoring Engine (Prioritizes <h3> Headlines; Excludes URLs & Snippets)
             │
             ▼
DesktopController Action Execution (pyautogui / pygetwindow / window focus)
```

---

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph UI_Layer ["🖥️ Frontend Interface (frontend.py)"]
        HUD["Quantum Sci-Fi HUD<br/>(Pygame + PyAudio)"]
        Sphere["3D Audio-Reactive Sphere & Reactor Core"]
        ChatUI["Conversation Feed & Interactive Input Box"]
        CamView["Optics HUD: Biometric Viewfinder<br/>⇄ 3D Virtual Agent Office (AgentOffice3D)"]
        Telemetry["Hardware Performance Monitor<br/>(CPU / RAM / GPU)"]
    end

    subgraph Vision_Subsystem ["👁️ Vision & Biometrics Engine (vision/)"]
        YuNet["YuNet ONNX Detector"]
        SFace["SFace ONNX Embedder"]
        BiometricCore["FaceRecognitionSystem"]
        KnownFacesDB[("known_faces.json")]
    end

    subgraph Bridge_Layer ["⚡ IPC Bridge Layer (JSON & Safe Locks)"]
        ChatBridge[("chat_bridge.json")]
        InputBridge[("input_bridge.json")]
        StatusBridge[("status_bridge.json")]
        AutoLearnBridge[("auto_learn_bridge.json")]
    end

    subgraph Reliability_And_Agents ["🤖 Multi-Agent & Reliability Framework (brain/)"]
        Orchestrator["AgentOrchestrator<br/>(11-Stage Pipeline)"]
        StockAnalyzer["StockAnalyzer<br/>(Live Market Intel)"]
        WebAnalyzer["WebsiteAnalyzer<br/>(Code & Security Audit)"]
        ImageStudio["ImageEngine<br/>(Google GenAI Studio)"]
        TaskManager["TaskManager & EventBus"]
        ContextMemory["Dual-Tier Context Memory<br/>(80% Similarity Protocol)"]
    end

    subgraph Core_Engine ["🧠 Backend Engine (neura.py)"]
        VoiceIO["Speech Recognition & Sarvam AI TTS"]
        Router["Intent Router & Dispatcher"]
        AlertSvc["Alert & Alarm Service"]
        DesktopCtrl["Desktop Automation Controller"]
        ScreenVision["Screen Vision Engine"]
    end

    subgraph External_APIs ["☁️ Cloud & System Services"]
        GenAI["Google GenAI (gemini-nano-banana-2.1)"]
        Sarvam["Sarvam AI Bulbul v4 TTS WebSocket"]
        Gemini["Google Gemini 2.0 Flash API"]
        Groq["Groq High-Speed LLM"]
        WinOS["Windows API / PyAutoGUI / Pycaw / Winsound"]
    end

    CamView <--> |Frames| BiometricCore
    HUD <--> |IPC| Bridge_Layer
    Bridge_Layer <--> Core_Engine
    Router --> Orchestrator
    Orchestrator --> StockAnalyzer & WebAnalyzer & ImageStudio & TaskManager
    ImageStudio --> GenAI
    VoiceIO --> Sarvam
    Router --> AlertSvc & DesktopCtrl & ScreenVision
    DesktopCtrl --> WinOS
```

---

## 🎨 UI & HUD Showcase

| HUD Module | Description | Visual Highlights |
| :--- | :--- | :--- |
| **Top Cyber Header** | Central system status and operational dashboard | Live pulsing status badge (`READY`, `LISTENING`, `PROCESSING`, `SPEAKING`), live digital clock, instant theme selector chips, and `MIC`/`CAM`/`3D AGTS`/`BOLD`/`CLR` toggles. |
| **Tactical Chat Feed** | Conversation stream & keyboard input | Formatted user bubbles (`YOU`) in cyan/blue glass and Neura responses (`NEURA`) in glowing theme accents with timestamps, smooth wheel scroll, and inline command input bar. |
| **Tactical Command Chips** | One-click action prompts | Instant action chips for `[JOKE]`, `[WEATHER]`, `[MEMORY]`, `[MUSIC]`, `[FILES]`, and `[TASKMGR]`. |
| **Quantum Reactor Core** | Audio-reactive visualizer | 3D mathematical dot sphere, rotating hexagon processor, cyan gap arcs, sweeping lasers, and radial reaction rays. |
| **Neura Optics** | Dynamic dual-mode viewport (Live Scanner ⇄ 3D Agent Facility) | Live camera feed with biometric face tracking, or full 3D isometric Agent Office featuring Central Hall, 4 department rooms, animated agent navigation (`IDLE` $\leftrightarrow$ `BUSY`), and 1-click view switching. |
| **Hardware Telemetry** | Task manager style live monitor | Cyber grid with neon green (CPU), purple (RAM), and amber (GPU/VRAM) real-time wave graphs. |

---

## 🛠️ Tech Stack

| Category | Technologies / Libraries |
| :--- | :--- |
| **Programming Language** | Python `3.11` (recommended) |
| **Visual & Creative Studio** | Google GenAI SDK (`google.genai`), Pillow (`PIL`), Base64 |
| **Computer Vision & Biometrics** | OpenCV 4.x (`cv2`), YuNet ONNX, SFace ONNX, NumPy |
| **Screen Vision & Desktop OCR** | Windows Media OCR (`winocr`), PyTesseract, Pillow (`PIL`), `ctypes` (Per-Monitor DPI v2) |
| **Market & Web Analytics** | BeautifulSoup4, Requests, Regex, Custom Market Math Models |
| **Graphical Interface** | Pygame 2.6, PyAudio |
| **LLM & AI Reasoning** | Google Gemini 2.0 Flash (`google-generativeai`), Groq API |
| **Speech & Audio** | Sarvam AI Neural TTS (`bulbul:v4-flash`, `ishita_enhi_companion`), `websockets`, Windows SAPI5 (`pyttsx3`), `SpeechRecognition` |
| **Alerts & Scheduling** | Autonomous Alert & Alarm Engine (`brain/alert_service.py`), Windows `winsound.Beep`, Persistent 0.5s Daemon |
| **OS Automation & Controls** | `pyautogui`, `pygetwindow`, `pycaw`, `screen_brightness_control`, `keyboard`, `webbrowser` |
| **Memory & Storage** | 3-Tier Cognitive Memory, Dual-Tier Context Protocol (`.agents/context_memory/`), SFace Vector DB |

---

## 📁 Project Directory Structure

```text
Neura_test_ai/
│
├── neura.py                         # Core AI assistant engine, execution loop, intent dispatching
├── frontend.py                      # Quantum Sci-Fi HUD, 3D sphere, biometric camera viewfinder (Pygame)
├── .env.example                     # Production environment configuration template
├── .env                             # Private API keys (Gemini, Groq, Sarvam, Weather, Image Key)
│
├── generated_image.png              # Standard active image output file
├── generated_poster.png             # Standard active poster output file
│
├── brain/                           # Cognitive intelligence and capability modules
│   ├── alert_service.py             # Intelligent Alert & Alarm engine (relative offsets, loophole resolution)
│   ├── intent_router.py             # Intent classification router (images, posters, stocks, websites)
│   ├── screen_vision.py             # Screen Vision engine: OCR, DPI scaling, semantic layouts
│   ├── desktop_controller.py        # Desktop controller: browser window focus, link clicks, typing
│   ├── file_manager.py              # File & folder discovery and CRUD operations
│   │
│   ├── creative/                    # Creative capabilities generation engine
│   │   ├── image_engine.py          # Google GenAI image & poster generator with auto-display
│   │   ├── music_engine.py          # Complete musical composition, lyrics & PCM WAV synthesizer
│   │   ├── video_engine.py          # Automated slideshow & video assembler
│   │   ├── document_engine.py       # Word (.docx) & HTML presentation generator
│   │   └── voice_multilingual.py    # Language detection & voice model routing
│   │
│   ├── reliability/                 # 11-Stage Verified Reliability Framework
│   │   ├── stock_analyzer.py        # Live stock & market intelligence engine with audit logs
│   │   ├── website_analyzer.py      # Website architecture, screen perception & security analyzer
│   │   ├── capability_registry.py   # Central catalog of all system capabilities
│   │   ├── task_planner.py          # DAG task planner with dependency validation
│   │   ├── safe_tool_executor.py    # Safe executor with timeouts, retries & error capture
│   │   ├── permission_manager.py    # Action categorization & security confirmation boundaries
│   │   └── audit_reporter.py        # Markdown & JSON audit report compiler
│   │
│   └── agents/                      # Multi-Agent personal AI subsystem
│       ├── orchestrator.py          # Central multi-agent coordinator & 11-stage pipeline runner
│       ├── project_agent.py         # Autonomous testing & diagnostics agent
│       ├── screen_agent.py          # Visual perception & terminal error inspector
│       ├── monitor_agent.py         # Background process & system health supervisor
│       └── skill_agent.py           # Domain skills & automated tool runner
│
├── .agents/context_memory/          # Dual-tier memory protocol storage
│   ├── active_context.json          # Live active context snapshot
│   ├── fixed_memory.json            # Permanent 80%+ similarity fixed memory records
│   └── temporary_memory.json        # Disposable / demoted temporary memory records
│
├── stock_reports/                   # Timestamped live stock and market intelligence reports
├── audit_reports/                   # Full system, website, and security audit reports
├── images/generated/                # High-resolution generated images and posters archive
│
├── vision/                          # Biometric Face Recognition subsystem (YuNet + SFace)
│   ├── face_recognition.py          # FaceRecognitionSystem class & metric matcher
│   ├── known_faces.json             # Multi-person enrolled face database
│   └── models/                      # YuNet & SFace ONNX neural weights
│
├── test_image_generator.py          # Verification suite for image/poster gen and GenAI SDK
├── test_stock_analyzer.py           # Verification suite for live stock & market intelligence
├── test_website_analyzer.py         # Verification suite for website features, screen vision & Q&A
├── test_alert_system.py             # Verification suite for relative offset alarms & loophole math
└── test_screen_vision.py            # Verification suite for Screen Vision & DPI scaling
```

---

## 🚀 Installation & Setup

### 1. Prerequisites
- **Operating System**: Windows 10 or Windows 11 (64-bit).
- **Python**: Python 3.10 to 3.12 installed ([python.org](https://www.python.org/downloads/)).
- **Hardware**: Standard audio input/microphone, speakers, and webcam.

### 2. Clone the Repository
```bash
git clone https://github.com/rka2005/Nura-AI.git
cd Nura-AI
```

### 3. Create a Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
pip install google-genai opencv-python numpy groq screen-brightness-control pycaw keyboard pyautogui psutil pyaudio websockets pygame
```

### 5. Configure Environment Variables (`.env`)
Copy the provided `.env.example` file to `.env`:
```bash
copy .env.example .env
```

Edit `.env` and fill in your actual credentials:
```env
# 1. Google Gemini AI APIs (Conversational Intelligence & Reasoning)
GEMINI_API_KEY="your_google_gemini_api_key_here"

# Dedicated Gemini API key for Google GenAI Image & Poster Generation
gemini_image_api_key="your_dedicated_gemini_image_api_key_here"

# 2. Groq LPU Inference (High-Speed Reasoning)
GROQ_API_KEY="your_groq_api_key_here"

# 3. Weather Telemetry
WEATHER_API="your_openweathermap_api_key_here"

# 4. Sarvam AI Neural Speech (TTS)
SARVAM_API_KEY="your_sarvam_api_key_here"
NEURA_TTS_PROVIDER="sarvam"
NEURA_TTS_MODEL="bulbul:v4-flash"
NEURA_TTS_LANGUAGE="en-IN"
NEURA_TTS_SPEAKER="ishita_enhi_companion"
```

---

## 🎮 Running Neura AI

### Launching the Complete System (HUD + AI Assistant + Biometrics)
```bash
python frontend.py
```

### Running Headless / Voice-Only Mode
```bash
python neura.py
```

---

## ⌨️ Command Cheatsheet

| Action Category | Example Commands / Triggers | Action Triggered |
| :--- | :--- | :--- |
| **Image Generation** | *"Generate an image of a nano banana dish in a fancy restaurant"* | Synthesizes image via Google GenAI, saves to `generated_image.png`, notifies user verbally and on HUD, and auto-opens on screen |
| **Poster Generation** | *"Generate poster of Cyberpunk AI Revolution with neon typography"* | Generates portrait poster via Google GenAI, saves to `generated_poster.png`, notifies user, and displays on screen |
| **Live Stock Intelligence** | *"Provide live stock report of Apple"*, *"Tell me the live stock of Reliance"* | Performs background real-time quote, technical momentum, and volume analysis; speaks summary and saves report |
| **Localized Stock Default** | *"Analyze the live stock"*, *"Tell me today's stock report"* | Inters user country and automatically audits top 2 national benchmark companies (e.g. Reliance & TCS in India) |
| **Website Architecture Analysis** | *"Analyze the website https://example.com and tell me full details"* | Performs deep code, DOM, and tech-stack audit; compiles full report with purpose, usage, and how-it-works breakdown |
| **On-Screen Website Analysis** | *"Analyze this website"*, *"Analyse this website and tell me the features"* | Automatically accesses active screen, detects browser window, fuses visual ScreenVision with DOM, and reports findings |
| **Website Security Q&A** | *"What are the security issues you found?"*, *"Is this website secure?"* | Contextually evaluates transport security, CSP, clickjacking risks, and missing security headers with remediation advice |
| **3D Agent Office (Show)** | *"Show the 3D visualization of the agent works"*, *"Open 3D office"* | Switches Neura Optics panel to interactive 3D virtual office |
| **3D Agent Office (Close)** | *"Close visualization"*, *"Show camera"*, *"Switch to camera"* | Closes 3D office and restores live camera feed in Neura Optics |
| **Alert (Relative Offset)** | *"I have a meeting after 5 minutes, so alert me before 2 minutes of that"* | Solves math loophole ($5-2=3\text{m}$) and schedules alert for 3m from now |
| **Alert (Contextual Meeting)** | *"Neura alert me after 10 minutes that I have an important client call"* | Sets 10m timer; delivers contextual reminder announcement when triggered |
| **Alarm (Direct Timer)** | *"Set an alarm for 5 minutes"*, *"Alert me in 30 seconds"* | Schedules direct countdown timer with audio chime & toast |
| **Screen Scene Vision** | *"What is currently open on my screen?"*, *"What's on my screen?"* | Analyzes active window, OCR elements, and summarizes visible UI landmarks |
| **Search Result Links** | *"Open the second Google search result"*, *"Click the first link"* | Focuses browser and clicks the clickable link title (excluding descriptions) |
| **Visual Identity** | *"Who am I?"* | Inspects camera stream; identifies Owner, Guest, or Unknown |
| **Volume Control** | *"Set volume to 60%"*, *"Mute volume"*, *"Unmute"* | Adjusts master Windows audio endpoints via `pycaw` |
| **Display Brightness** | *"Increase brightness"*, *"Set brightness to 80%"* | Modifies monitor brightness via WMI |
| **System Diagnostics** | *"Test my project"*, *"Run system reliability diagnostics"* | Executes complete 11-stage project diagnostics and reliability health check |

---

## 🕹️ HUD Hotkeys & Shortcuts

- **`1`**: Switch to **Orange / Gold** Theme (Classic Core)
- **`2`**: Switch to **Neon Purple** Theme (Cyberpunk)
- **`3`**: Switch to **Battle Red** Theme (Combat Matrix)
- **`4`**: Switch to **Bio Matrix** Theme (Emerald Scanner)
- **`U`**: Toggle **Ultra-Bold** HUD Line Geometry
- **`Enter`**: Send typed command in the input box
- **`Esc`**: Clear current input box text
- **`Mouse Wheel`**: Scroll through chat history inside the conversation panel

---

## 👤 Developer & Contact

**Neura AI** is designed and actively developed by **Rohit Kumar Adak**.

- **Author**: Rohit Kumar Adak
- **Email**: [rohitadak0@gmail.com](mailto:rohitadak0@gmail.com)
- **Phone**: `+91 834875905`
- **GitHub**: [@rka2005](https://github.com/rka2005)
- **Repository**: [https://github.com/rka2005/Nura-AI](https://github.com/rka2005/Nura-AI)

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

<div align="center">
  <sub>Built with passion for next-generation Human-AI interaction.</sub>
</div>
