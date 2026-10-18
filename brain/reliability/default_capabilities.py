"""
Neura Reliability Framework - Default Capability Registration.
Binds core assistant capabilities, creative engines, diagnostics, and desktop tools
into the CapabilityRegistry with schemas, permissions, and health checks.
"""

import os
from typing import Optional, List, Dict, Any
from brain.reliability.capability_registry import CapabilityRegistry, Capability, HealthStatus
from brain.creative.image_engine import ImageEngine
from brain.creative.music_engine import MusicEngine
from brain.creative.video_engine import VideoEngine
from brain.creative.voice_multilingual import VoiceMultilingualEngine
from brain.creative.document_engine import DocumentEngine
from brain.reliability.project_analyzer import ProjectAnalyzer

def register_all_capabilities(registry: CapabilityRegistry, workspace: Optional[str] = None):
    ws = workspace or os.getcwd()

    img_engine = ImageEngine(workspace=ws)
    music_engine = MusicEngine(workspace=ws)
    video_engine = VideoEngine(workspace=ws)
    voice_engine = VoiceMultilingualEngine()
    doc_engine = DocumentEngine(workspace=ws)
    analyzer = ProjectAnalyzer(workspace=ws)

    # 1. Image & Poster Generation (Google GenAI gemini-nano-banana-2.1 with aesthetic fallback)
    def _handle_image_gen(prompt: str = "Aesthetic concept visualization", **kw):
        p = prompt or kw.get("description", "Aesthetic visualization")
        art_type = kw.get("artifact_type") or ("poster" if "poster" in str(p).lower() else "image")
        success, out_path, details = img_engine.generate_image_or_poster(
            clean_prompt=p if isinstance(p, str) else str(p),
            prompt=p if isinstance(p, str) else str(p),
            artifact_type=art_type,
            auto_display=kw.get("auto_display", True),
            **kw
        )
        if success:
            return True, out_path, f"{art_type.capitalize()} successfully generated and saved to '{out_path}'."
        return False, "", details.get("error", "Image generation failed.")

    registry.register(Capability(
        name="image_generation",
        category="creative",
        description="Generates visual graphics, posters, and illustrations using Google GenAI or aesthetic engine.",
        provider="google_genai_pillow",
        required_permission="SUGGEST",
        dependencies=["PIL", "google.genai"],
        timeout_sec=45.0,
        supported_operations=["generate_image", "generate_poster", "draw", "render_graphic"],
        handler=_handle_image_gen
    ))

    registry.register(Capability(
        name="poster_generation",
        category="creative",
        description="Generates cinematic visual posters with typography and auto-displays on screen.",
        provider="google_genai_pillow",
        required_permission="SUGGEST",
        dependencies=["PIL", "google.genai"],
        timeout_sec=45.0,
        supported_operations=["generate_poster", "create_poster", "make_poster"],
        handler=lambda prompt=None, **kw: _handle_image_gen(prompt, artifact_type="poster", **kw)
    ))

    registry.register(Capability(
        name="image_generation_local",
        category="creative",
        description="Offline local fallback for image rendering and graphics.",
        provider="local_pillow",
        required_permission="SUGGEST",
        dependencies=["PIL"],
        timeout_sec=20.0,
        supported_operations=["generate_image", "draw"],
        handler=_handle_image_gen
    ))

    # 2. Image Editing
    registry.register(Capability(
        name="image_editing",
        category="creative",
        description="Resizes, crops, enhances, and applies filters or watermarks to images.",
        provider="local_pillow",
        required_permission="EXECUTE",
        dependencies=["PIL"],
        timeout_sec=30.0,
        supported_operations=["edit_image", "crop", "resize", "filter"],
        handler=lambda input_path=None, **kw: img_engine.edit_image(input_path or kw.get("image_path", ""), **kw)
    ))

    # 3. Complete Music Composition
    def _handle_music_comp(theme: str = "Inspiration", prompt: str = None, **kw):
        t = theme or prompt or "Creative Symphony"
        return music_engine.compose_complete_song(t, **kw)

    registry.register(Capability(
        name="music_generation",
        category="creative",
        description="Generates complete musical songs, lyrics, and instrumental tracks.",
        provider="local_synth",
        required_permission="SUGGEST",
        dependencies=["wave"],
        timeout_sec=40.0,
        supported_operations=["compose_song", "generate_music", "make_track"],
        handler=_handle_music_comp
    ))

    # 4. Music Lyrics Generation
    registry.register(Capability(
        name="music_lyrics_generation",
        category="creative",
        description="Generates structured song lyrics with verses, chorus, bridge, and tempo.",
        provider="local",
        required_permission="SUGGEST",
        timeout_sec=25.0,
        supported_operations=["generate_lyrics", "write_lyrics"],
        handler=lambda theme=None, prompt=None, **kw: music_engine.generate_lyrics(theme or prompt or "Inspiration", **kw)
    ))

    # 5. Music Audio Synthesis
    registry.register(Capability(
        name="music_audio_synthesis",
        category="creative",
        description="Synthesizes harmonic 16-bit PCM WAV instrumental audio tracks.",
        provider="local_synth",
        required_permission="SUGGEST",
        dependencies=["wave"],
        timeout_sec=30.0,
        supported_operations=["synthesize_instrumental_audio", "generate_audio"],
        handler=lambda **kw: music_engine.synthesize_instrumental_audio(duration_sec=kw.get("duration_sec", 6.0))
    ))

    # 6. Video Assembly
    registry.register(Capability(
        name="video_assembly",
        category="creative",
        description="Compiles ordered sequences of images, title cards, and subtitles into video files.",
        provider="opencv",
        required_permission="EXECUTE",
        dependencies=["cv2", "PIL"],
        timeout_sec=60.0,
        supported_operations=["assemble_slideshow_video", "create_video", "compile_video"],
        handler=lambda image_paths=None, **kw: video_engine.assemble_slideshow_video(image_paths or kw.get("images", []), **kw)
    ))

    # 7. Language Detection & Multilingual Voice
    registry.register(Capability(
        name="language_detection",
        category="voice",
        description="Detects language of natural language text and selects optimal voice synthesis model.",
        provider="local",
        required_permission="OBSERVE",
        timeout_sec=5.0,
        supported_operations=["detect_language", "get_voice_backend"],
        handler=lambda text=None, prompt=None, **kw: voice_engine.detect_language(text or prompt or "")
    ))

    # 8. Document Generation (.docx)
    registry.register(Capability(
        name="document_generation",
        category="document",
        description="Generates formatted Microsoft Word (.docx) documents and reports.",
        provider="python_docx",
        required_permission="EXECUTE",
        dependencies=["docx"],
        timeout_sec=30.0,
        supported_operations=["generate_docx_document", "create_document", "write_report"],
        handler=lambda title=None, sections=None, prompt=None, **kw: doc_engine.generate_docx_document(title or prompt or "Neura Report", sections, **kw)
    ))

    # 9. Presentation Deck Generation (.html)
    registry.register(Capability(
        name="presentation_deck",
        category="document",
        description="Creates interactive HTML5 presentation decks with slide animations and dark mode theme.",
        provider="local_html",
        required_permission="EXECUTE",
        timeout_sec=30.0,
        supported_operations=["generate_presentation_deck", "create_slides", "make_presentation"],
        handler=lambda deck_title=None, slides=None, title=None, prompt=None, **kw: doc_engine.generate_presentation_deck(deck_title or title or prompt or "Presentation Deck", slides, **kw)
    ))

    # 10. Project & Architecture Analyzer
    registry.register(Capability(
        name="project_analysis",
        category="diagnostic",
        description="Analyzes project architecture, dependencies, security risks, and code quality.",
        provider="local_ast",
        required_permission="OBSERVE",
        timeout_sec=45.0,
        supported_operations=["analyze_local_project", "inspect_architecture"],
        handler=lambda target_path=None, **kw: analyzer.analyze_local_project(target_path)
    ))

    # 11. Website & Web App Analyzer
    from brain.reliability.website_analyzer import get_website_analyzer
    web_analyzer = get_website_analyzer(workspace=ws)

    registry.register(Capability(
        name="website_analysis",
        category="diagnostic",
        description="Analyzes websites: code checkup, security headers, frameworks, features (usage/purpose/how it works), and security Q&A.",
        provider="local_web_inspector",
        required_permission="OBSERVE",
        timeout_sec=60.0,
        supported_operations=["analyze_website", "inspect_website", "website_features", "audit_website", "answer_website_question"],
        handler=lambda target_url=None, url=None, query="", question_type=None, is_qa=False, **kw: (
            web_analyzer.answer_website_question(query=query, target=target_url or url, question_type=question_type, **kw)
            if (is_qa or question_type)
            else web_analyzer.analyze_website(target=target_url or url, query=query, **kw)
        )
    ))

    # 12. Stock Market & Equity Intelligence Analyzer
    from brain.reliability.stock_analyzer import get_stock_analyzer
    stock_analyzer = get_stock_analyzer(workspace=ws)

    registry.register(Capability(
        name="stock_market_analysis",
        category="diagnostic",
        description="Analyzes live stocks: real-time quotes, technical momentum, country benchmarks, valuation, and reports.",
        provider="local_financial_engine",
        required_permission="OBSERVE",
        timeout_sec=30.0,
        supported_operations=["analyze_live_stock", "stock_report", "live_stock", "market_analysis"],
        handler=lambda company=None, query="", **kw: stock_analyzer.analyze_live_stock(company=company, query=query)
    ))


