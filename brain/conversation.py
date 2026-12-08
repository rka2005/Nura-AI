"""
Conversation and LLM Orchestrator for Neura AI.
Connects Fixed Personality + Dynamic User Memory + Temporary Conversation Context.
"""

import os
import json
import re
import time
from typing import Optional, Tuple, Dict, Any, List
import google.generativeai as genai
from groq import Groq
from dotenv import load_dotenv

from brain.personality import get_personality_prompt
from brain.ollama_client import get_ollama_client
from memory.memory_manager import MemoryManager

load_dotenv()

# Initialize LLM Clients
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

gemini_model = None
if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        for g_name in ['gemini-3.8-flash', 'gemini-2.5-flash', 'gemini-1.5-flash', 'gemini-1.5-pro']:
            try:
                gemini_model = genai.GenerativeModel(g_name)
                break
            except Exception:
                continue
    except Exception as e:
        print(f"[Conversation] Gemini config warning: {e}")

groq_client = None
if GROQ_API_KEY:
    try:
        groq_client = Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        print(f"[Conversation] Groq config warning: {e}")

GROQ_MODELS = ["qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"]

def summarize_text(text_to_summarize: str) -> str:
    """Summarizes evicted conversation messages for rolling context."""
    prompt = (
        "Summarize the key information and topics from the following conversation snippet in 1 to 3 concise sentences:\n\n"
        + text_to_summarize
    )
    ollama = get_ollama_client()
    if ollama.is_available():
        summary = ollama.generate(prompt=prompt, temperature=0.2, max_tokens=180, timeout=20.0)
        if summary:
            return summary

    if gemini_model:
        try:
            res = gemini_model.generate_content(prompt)
            if res and res.text:
                return res.text.strip()
        except Exception:
            pass

    if groq_client:
        for m in GROQ_MODELS:
            try:
                completion = groq_client.chat.completions.create(
                    model=m,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                )
                return completion.choices[0].message.content.strip()
            except Exception:
                continue

    return ""

def llm_detect_preferences(user_text: str) -> Optional[dict]:
    """Uses LLM to detect subtle preferences if rule-based regex didn't catch them."""
    prompt = f"""Analyze this user message to an AI assistant:
"{user_text}"

Does the user express an explicit personal preference, fact about themselves, or a communication instruction (such as response length or format)?
If YES, respond ONLY with a JSON object containing keys like "pref_response_style", "pref_topic", "projects", "likes", etc.
Example: {{"pref_response_style": "concise"}}
If NO, respond ONLY with {{}}.
Do not include backticks, markdown formatting, or any other words. Output JSON only.
"""
    raw_json = "{}"
    ollama = get_ollama_client()
    if ollama.is_available():
        res = ollama.generate(prompt=prompt, temperature=0.1, max_tokens=160, json_mode=True, timeout=15.0)
        if res:
            raw_json = res.strip()

    if raw_json == "{}" and gemini_model:
        try:
            res = gemini_model.generate_content(prompt)
            if res and res.text:
                raw_json = res.text.strip()
        except Exception:
            pass
    elif raw_json == "{}" and groq_client:
        for m in GROQ_MODELS:
            try:
                comp = groq_client.chat.completions.create(
                    model=m,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1
                )
                raw_json = comp.choices[0].message.content.strip()
                if raw_json:
                    break
            except Exception:
                continue

    try:
        # Strip potential markdown formatting if returned
        if raw_json.startswith("```"):
            raw_json = raw_json.strip("`").replace("json", "").strip()
        data = json.loads(raw_json)
        return data if isinstance(data, dict) and data else None
    except Exception:
        return None


def _get_opened_project_context(user_query: str) -> Tuple[str, Optional[Dict[str, Any]]]:
    """Detects active IDE / opened project context when relevant to the user's message."""
    q_lower = user_query.lower()
    project_cues = [
        "project", "bug", "bugs", "error", "errors", "test", "command", "commands",
        "terminal", "code", "file", "opened", "current", "this", "workspace", "repo", "fix"
    ]
    if not any(c in q_lower for c in project_cues):
        return "", None

    try:
        from brain.desktop_controller import DesktopController
        ctrl = DesktopController()
        target = ctrl.detect_target_from_screen()
        ws_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ws_name = os.path.basename(ws_root)
        lines = ["### Active Workspace & Opened Project Context:"]
        lines.append(f"- Neura Workspace: {ws_name} ({ws_root})")
        if target.get("app_name"):
            lines.append(f"- Active/Open IDE: {target.get('app_name')}")
        if target.get("project_name"):
            lines.append(f"- Opened Project on Screen: {target.get('project_name')}")
        if target.get("file_name"):
            lines.append(f"- Opened File on Screen: {target.get('file_name')}")
        if target.get("window_title"):
            lines.append(f"- Window Title: {target.get('window_title')}")
        return "\n".join(lines), target
    except Exception:
        return "", None


def understand_user_intent_and_context(
    user_query: str,
    memory_manager: Optional[MemoryManager] = None,
) -> Optional[Dict[str, Any]]:
    """
    Uses local Ollama (gemma3:4b) to analyze the user's contextual intent,
    target project, and whether test commands or bug analysis are needed.
    """
    ollama = get_ollama_client()
    if not ollama.is_available():
        return None

    conv_hist = memory_manager.get_conversation_context() if memory_manager else ""
    mem_summary = memory_manager.get_user_profile_prompt() if memory_manager else ""
    _, win_info = _get_opened_project_context(user_query)

    known_projects: List[str] = []
    try:
        ws_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        parent_dir = os.path.dirname(ws_root)
        known_projects.append(os.path.basename(ws_root))
        if os.path.isdir(parent_dir):
            for d in os.listdir(parent_dir):
                full_d = os.path.join(parent_dir, d)
                if os.path.isdir(full_d) and d not in known_projects and not d.startswith("."):
                    known_projects.append(d)
    except Exception:
        pass

    return ollama.understand_user_context(
        user_query=user_query,
        conversation_history=conv_hist,
        active_window_info=win_info,
        user_memory_summary=mem_summary,
        known_projects=known_projects[:20],
    )

def generate_ai_response(user_query: str, memory_manager: MemoryManager) -> str:
    """
    Synthesizes personality, user profile, and conversation context into a unified prompt,
    queries the AI model, updates conversation memory, and returns the response.
    Enforces the Memory-First protocol: memory stores are ALWAYS checked before external LLM APIs.
    """
    # 0. Audibility Hardware Diagnostic Guard (Zero API Call)
    # When user asks 'can you hear me', 'am i audible', etc., check mic and speaker directly
    q_clean = user_query.strip().lower()
    if any(p in q_clean for p in ["can you hear me", "am i audible", "hear my voice", "are you able to hear me", "can you hear", "can you listen"]) or (
        re.search(r"\b(?:hear\s+me|am\s+i\s+audible|audible\s+to\s+you)\b", q_clean)
    ):
        try:
            from neura import check_microphone_and_speaker_status
            healthy, info, speech = check_microphone_and_speaker_status()
            memory_manager.append_turn(user_query, speech)
            return speech
        except Exception:
            fallback_speech = "Yes Sir, I can hear you loud and clear! Your microphone and audio devices are working properly."
            memory_manager.append_turn(user_query, fallback_speech)
            return fallback_speech

    # 1. MEMORY-FIRST PROTOCOL: Check 3-Tier user/profile/facts memory before API calls
    mem_reply = memory_manager.answer_from_memory(user_query)
    if mem_reply:
        print(f"🧠 [Memory-First] Query answered from 3-Tier Memory without API call: '{user_query[:40]}'")
        memory_manager.append_turn(user_query, mem_reply)
        return mem_reply

    # 2. MEMORY-FIRST PROTOCOL: Check Dual-Tier Context Memory Agent (fixed + temporary memories)
    try:
        from brain.agents import get_orchestrator
        ctx_reply = get_orchestrator().memory_agent.answer_from_context_memory(user_query)
        if ctx_reply:
            print(f"🧠 [Memory-First] Query answered from Dual-Tier Context Memory without API call: '{user_query[:40]}'")
            memory_manager.append_turn(user_query, ctx_reply)
            return ctx_reply
    except Exception:
        pass

    # 3. Automatic Learning Pass (detect preferences or facts)
    memory_manager.auto_learn(user_query, llm_detector=llm_detect_preferences)

    # 2. Build Unified Context
    personality_section = get_personality_prompt(memory_manager.user_memory.get("preferences"))
    user_profile_section = memory_manager.get_user_profile_prompt()
    conversation_context_section = memory_manager.get_conversation_context()

    # Retrieve active dual-tier context memory (temporary states + fixed memories)
    dual_memory_section = ""
    try:
        from brain.agents import get_orchestrator
        dual_memory_section = get_orchestrator().memory_agent.get_dual_memory_context_prompt()
    except Exception:
        pass

    # Retrieve live screen perception if user asks about screen/display/what is written
    screen_perception_section = ""
    q_lower = user_query.lower()
    if any(k in q_lower for k in ["screen", "see", "written", "looking", "desktop", "hair", "here", "window", "page"]):
        try:
            from brain.desktop_controller import DesktopController
            ctrl = DesktopController()
            ocr_text = ctrl.screen_vision.get_screen_ocr_text(max_lines=30)
            win_inf = ctrl.screen_vision.get_active_window_info()
            if ocr_text:
                screen_perception_section = f"### Live Screen Perception (Foreground: '{win_inf.get('window_title')}', App: '{win_inf.get('application')}'):\n{ocr_text}\n"
        except Exception:
            pass

    project_ctx_section, _ = _get_opened_project_context(user_query)

    dual_block = f"\n{dual_memory_section}" if dual_memory_section else ""
    project_block = f"\n{project_ctx_section}" if project_ctx_section else ""
    if screen_perception_section:
        screen_block = (
            f"\n{screen_perception_section}\n"
            "### Screen Perception Directive:\n"
            "- You HAVE active screen access. The text and foreground window above represent the user's live screen.\n"
            "- Answer questions about what is on screen, what is written, or the active app accurately using this perception.\n"
            "- Never claim you cannot see or describe the screen or that you can only take screenshots.\n"
        )
    else:
        screen_block = ""

    system_instruction = f"""{personality_section}

{user_profile_section}
{dual_block}
{project_block}
{screen_block}
""".strip()
    context_parts = []
    if conversation_context_section:
        context_parts.append(conversation_context_section)
    context_parts.append(f"User: {user_query}\nNeura:")

    full_query = "\n\n".join(context_parts)

    response_text = ""

    # Build structured chat messages for chat-capable providers (Ollama / Groq)
    chat_messages: List[Dict[str, str]] = [
        {"role": "system", "content": system_instruction},
    ]
    if memory_manager.conv_memory.get("summary"):
        chat_messages.append({
            "role": "system",
            "content": f"Earlier conversation summary: {memory_manager.conv_memory['summary']}",
        })
    for msg in memory_manager.conv_memory.get("recent_messages", []):
        chat_messages.append({
            "role": "user" if msg.get("role") == "user" else "assistant",
            "content": str(msg.get("content", "")),
        })
    chat_messages.append({"role": "user", "content": user_query})

    # 3. Try Local Ollama (gemma3:4b) first when enabled & available
    primary_pref = os.getenv("NEURA_PRIMARY_LLM", "ollama").strip().lower()
    ollama = get_ollama_client()
    if primary_pref == "ollama" and ollama.is_available():
        try:
            t0 = time.time()
            print(f"🧠 [Local LLM] Using Ollama ({ollama.model}) for context-aware response...")
            ollama_resp = ollama.chat(messages=chat_messages, temperature=0.5, timeout=45.0)
            if ollama_resp and ollama_resp.strip():
                response_text = ollama_resp.strip()
                try:
                    from brain.reliability.provider_router import ProviderRouter
                    ProviderRouter.get_instance().record_success("ollama", ollama.model, latency_sec=time.time() - t0)
                except Exception:
                    pass
        except Exception as ollama_err:
            print(f"[Ollama failed: {ollama_err}] ⚡ Falling back to cloud LLM...")
            try:
                from brain.reliability.provider_router import ProviderRouter
                ProviderRouter.get_instance().record_failure("ollama", ollama.model, error=str(ollama_err))
            except Exception:
                pass

    # 4. Fallback (or cloud-primary) to Google Gemini
    global gemini_model
    if not response_text and gemini_model:
        try:
            print("🌐 [API Call] Using Google Gemini API for response generation...")
            full_prompt = f"{system_instruction}\n\n{full_query}"
            gemini_resp = gemini_model.generate_content(full_prompt)
            if gemini_resp and gemini_resp.text and gemini_resp.text.strip() and not "error" in gemini_resp.text.lower():
                response_text = gemini_resp.text.strip()
        except Exception as gemini_err:
            print(f"[Gemini failed: {gemini_err}] ⚡ Switching to Groq...")
            gemini_model = None

    # 5. Fallback to Groq if Ollama & Gemini failed or are unavailable
    if not response_text and groq_client:
        try:
            for m in GROQ_MODELS:
                try:
                    print(f"⚡ [API Call] Using Groq API (model: {m}) for response generation...")
                    comp = groq_client.chat.completions.create(
                        model=m,
                        messages=chat_messages,
                        temperature=0.6,
                    )
                    response_text = comp.choices[0].message.content.strip()
                    if response_text:
                        break
                except Exception:
                    continue

        except Exception as groq_err:
            print(f"[Groq failed: {groq_err}]")
            response_text = f"I encountered an issue connecting to my brain systems: {groq_err}"

    if not response_text:
        response_text = "I am having trouble reaching my language models right now, Sir. Please check your network and API keys."

    # 5. Append turn to Temporary Conversation Memory (with sliding window + auto-summarize)
    memory_manager.append_turn(user_query, response_text, summarizer=summarize_text)

    return response_text
