"""
Intent Router for Neura AI.
Classifies user queries into System Actions, Memory Operations, External Lookups, or Conversational Queries.
"""

import re
from typing import Tuple, Dict, Any, Optional

class IntentType:
    EXIT = "EXIT"
    SYSTEM_VOLUME = "SYSTEM_VOLUME"
    SYSTEM_BRIGHTNESS = "SYSTEM_BRIGHTNESS"
    SYSTEM_CAMERA = "SYSTEM_CAMERA"
    VISION_FACE_RECOGNIZE = "VISION_FACE_RECOGNIZE"
    SYSTEM_APP_OPEN = "SYSTEM_APP_OPEN"
    SYSTEM_APP_CLOSE = "SYSTEM_APP_CLOSE"
    SYSTEM_NOTES = "SYSTEM_NOTES"
    SYSTEM_REMINDER = "SYSTEM_REMINDER"
    SYSTEM_ALERT_SET = "SYSTEM_ALERT_SET"
    SYSTEM_ALERT_LIST = "SYSTEM_ALERT_LIST"
    SYSTEM_ALERT_CANCEL = "SYSTEM_ALERT_CANCEL"
    SYSTEM_ALERT_STOP = "SYSTEM_ALERT_STOP"
    SYSTEM_NOTIFICATION_QUERY = "SYSTEM_NOTIFICATION_QUERY"
    SYSTEM_NOTIFICATION_CLEAR = "SYSTEM_NOTIFICATION_CLEAR"
    SYSTEM_MEDIA = "SYSTEM_MEDIA"
    SYSTEM_YOUTUBE_PLAY = "SYSTEM_YOUTUBE_PLAY"
    SYSTEM_YOUTUBE_SEARCH = "SYSTEM_YOUTUBE_SEARCH"
    SYSTEM_NETWORK_SPEED = "SYSTEM_NETWORK_SPEED"
    SYSTEM_CONDITION = "SYSTEM_CONDITION"
    SYSTEM_FOLDER_OPEN = "SYSTEM_FOLDER_OPEN"
    SYSTEM_FILE_OPEN = "SYSTEM_FILE_OPEN"
    SYSTEM_JOKE = "SYSTEM_JOKE"
    SYSTEM_PERMISSION = "SYSTEM_PERMISSION"
    SYSTEM_BACKGROUND_STATUS = "SYSTEM_BACKGROUND_STATUS"
    SYSTEM_SCREEN_AND_BACKGROUND_STATUS = "SYSTEM_SCREEN_AND_BACKGROUND_STATUS"
    SYSTEM_AUDIBILITY_CHECK = "SYSTEM_AUDIBILITY_CHECK"
    
    COMMUNICATION_EMAIL = "COMMUNICATION_EMAIL"
    COMMUNICATION_WHATSAPP = "COMMUNICATION_WHATSAPP"
    
    MEMORY_CLEAR = "MEMORY_CLEAR"
    MEMORY_INSPECT = "MEMORY_INSPECT"
    MEMORY_RESET_CONVERSATION = "MEMORY_RESET_CONVERSATION"
    MEMORY_REMEMBER = "MEMORY_REMEMBER"
    MEMORY_CONTEXT_QUERY = "MEMORY_CONTEXT_QUERY"

    LOOKUP_WIKIPEDIA = "LOOKUP_WIKIPEDIA"
    LOOKUP_SEARCH = "LOOKUP_SEARCH"
    LOOKUP_WEATHER = "LOOKUP_WEATHER"

    MOOD_SUPPORT = "MOOD_SUPPORT"
    
    # Desktop Automation
    DESKTOP_SEARCH_IN_TAB = "DESKTOP_SEARCH_IN_TAB"
    DESKTOP_TYPE = "DESKTOP_TYPE"
    DESKTOP_HOTKEY = "DESKTOP_HOTKEY"
    DESKTOP_FIRST_LINK = "DESKTOP_FIRST_LINK"
    DESKTOP_SCREENSHOT = "DESKTOP_SCREENSHOT"

    # Screen Vision
    SCREEN_DESCRIBE = "SCREEN_DESCRIBE"
    SCREEN_CLICK = "SCREEN_CLICK"
    SCREEN_OPEN = "SCREEN_OPEN"
    SCREEN_PLAY = "SCREEN_PLAY"
    SCREEN_SCROLL = "SCREEN_SCROLL"
    SCREEN_TYPE = "SCREEN_TYPE"
    SCREEN_SEARCH = "SCREEN_SEARCH"
    SCREEN_INTERACT = "SCREEN_INTERACT"

    # File CRUD Operations
    FILE_CREATE = "FILE_CREATE"
    FILE_READ = "FILE_READ"
    FILE_UPDATE = "FILE_UPDATE"
    FILE_DELETE = "FILE_DELETE"
    FILE_LIST = "FILE_LIST"

    # Multi-Agent Orchestration
    AGENT_PROJECT_TEST = "AGENT_PROJECT_TEST"
    AGENT_PROJECT_TEST_COMMANDS = "AGENT_PROJECT_TEST_COMMANDS"
    AGENT_PROJECT_FIND_BUGS = "AGENT_PROJECT_FIND_BUGS"
    AGENT_PROJECT_DIAGNOSTIC = "AGENT_PROJECT_DIAGNOSTIC"
    AGENT_MONITOR_START = "AGENT_MONITOR_START"
    AGENT_MONITOR_STOP = "AGENT_MONITOR_STOP"
    AGENT_STATUS = "AGENT_STATUS"
    AGENT_SKILL_LEARN = "AGENT_SKILL_LEARN"
    AGENT_SKILL_RUN = "AGENT_SKILL_RUN"
    AGENT_SCREEN_INSPECT = "AGENT_SCREEN_INSPECT"
    AGENT_OFFICE_SHOW = "AGENT_OFFICE_SHOW"
    AGENT_OFFICE_CLOSE = "AGENT_OFFICE_CLOSE"
    AGENT_TERMINAL_VIEW_SHOW = "AGENT_TERMINAL_VIEW_SHOW"
    AGENT_TERMINAL_VIEW_CLOSE = "AGENT_TERMINAL_VIEW_CLOSE"
    AGENT_COMPUTER_USE = "AGENT_COMPUTER_USE"
    AGENT_VULNERABILITY_SCAN = "AGENT_VULNERABILITY_SCAN"
    AGENT_ERROR_AUDIT = "AGENT_ERROR_AUDIT"
    AGENT_FULL_AUDIT_REPORT = "AGENT_FULL_AUDIT_REPORT"

    # Creative Capabilities & Reliability Expansion
    CREATIVE_IMAGE_GEN = "CREATIVE_IMAGE_GEN"
    CREATIVE_IMAGE_EDIT = "CREATIVE_IMAGE_EDIT"
    CREATIVE_MUSIC_GEN = "CREATIVE_MUSIC_GEN"
    CREATIVE_VIDEO_ASSEMBLE = "CREATIVE_VIDEO_ASSEMBLE"
    CREATIVE_DOCUMENT_GEN = "CREATIVE_DOCUMENT_GEN"
    CREATIVE_PRESENTATION_GEN = "CREATIVE_PRESENTATION_GEN"
    SYSTEM_RELIABILITY_DIAGNOSTICS = "SYSTEM_RELIABILITY_DIAGNOSTICS"
    SYSTEM_AUDIT_REPORT = "SYSTEM_AUDIT_REPORT"
    WEBSITE_ANALYSIS = "WEBSITE_ANALYSIS"
    STOCK_MARKET_ANALYSIS = "STOCK_MARKET_ANALYSIS"

    CONVERSATION = "CONVERSATION"


def _extract_whatsapp_details(query: str) -> Optional[Dict[str, Any]]:
    """
    Extracts recipient and message for WhatsApp intents.
    Returns dict with recipient, message, and target_app or None.
    """
    q = query.strip()
    ql = q.lower()

    # Must contain whatsapp keyword or messaging pattern
    if not any(k in ql for k in ["whatsapp", "whats app", "what's app"]):
        return None

    # Strip conversational filler prefixes
    cleaned = re.sub(r"^(?:neura\s+|can\s+you\s+|could\s+you\s+|please\s+|i\s+want\s+to\s+|now\s+)+", "", q, flags=re.IGNORECASE).strip()

    # Connector regex: saying that, saying, that, with message, message:, telling him, telling her, with text, :
    connector_regex = r"\s+(?:saying\s+that|saying|that|with\s+message|message\s*:|telling\s+(?:him|her)\s+that|telling\s+(?:him|her)|with\s+text|:)\s*"

    # 1. Pattern with connector: "to <recipient> <connector> <message>" or "whatsapp <recipient> <connector> <message>"
    m = re.search(r"(?:(?:send\s+(?:a\s+)?(?:whatsapp|whats\s+app)(?:\s+message)?\s+to\s+)|(?:(?:whatsapp|whats\s+app)(?:\s+to)?\s+)|(?:send\s+(?:a\s+)?message\s+to\s+)|(?:send\s+(?:a\s+)?message\s+on\s+(?:whatsapp|whats\s+app)\s+to\s+)|(?:open\s+(?:whatsapp|whats\s+app)(?:\s+web)?(?:\s+and)?\s+send\s+(?:a\s+)?message\s+to\s+))(.+?)" + connector_regex + r"(.*)$", cleaned, re.IGNORECASE)
    if m:
        rec = m.group(1).strip()
        msg = m.group(2).strip()
        rec = re.sub(r"\s+on\s+(?:whatsapp|whats\s+app)$", "", rec, flags=re.IGNORECASE).strip()
        if rec and rec.lower() not in ["web", "app", "application"]:
            return {"recipient": rec, "message": msg, "target_app": "whatsapp"}

    # 2. General connector fallback: any query with 'to <recipient> <connector> <message>'
    m_gen_conn = re.search(r"\bto\s+(.+?)" + connector_regex + r"(.*)$", cleaned, re.IGNORECASE)
    if m_gen_conn:
        rec = m_gen_conn.group(1).strip()
        msg = m_gen_conn.group(2).strip()
        rec = re.sub(r"\s+on\s+(?:whatsapp|whats\s+app)$", "", rec, flags=re.IGNORECASE).strip()
        if rec and rec.lower() not in ["web", "app", "application"]:
            return {"recipient": rec, "message": msg, "target_app": "whatsapp"}

    # 3. Direct pattern without connector (e.g. "whatsapp <recipient> <message>")
    m_no_conn = re.search(r"(?:(?:send\s+(?:a\s+)?(?:whatsapp|whats\s+app)(?:\s+message)?\s+to)|(?:(?:whatsapp|whats\s+app)\s+(?:to\s+)?)|(?:send\s+(?:a\s+)?message\s+to))\s+([^\s:,]+(?:\s+[^\s:,]+)?)\s*(.*)$", cleaned, re.IGNORECASE)
    if m_no_conn:
        rec = m_no_conn.group(1).strip()
        msg = m_no_conn.group(2).strip()
        rec = re.sub(r"\s+on\s+(?:whatsapp|whats\s+app)$", "", rec, flags=re.IGNORECASE).strip()
        if rec and rec.lower() not in ["web", "app", "application"]:
            return {"recipient": rec, "message": msg, "target_app": "whatsapp"}

    # 4. Fallback: "send whatsapp message to <recipient>"
    m_fall = re.search(r"(?:whatsapp|whats\s+app).*\bto\s+([^\s:,]+(?:\s+[^\s:,]+)?)", cleaned, re.IGNORECASE)
    if m_fall:
        rec = m_fall.group(1).strip()
        rec = re.sub(r"\s+on\s+(?:whatsapp|whats\s+app)$", "", rec, flags=re.IGNORECASE).strip()
        if rec and rec.lower() not in ["web", "app", "application"]:
            return {"recipient": rec, "message": "", "target_app": "whatsapp"}

    return None

def _extract_email_details(query: str) -> Optional[Dict[str, Any]]:
    """
    Extracts recipient, sender (optional), subject (optional), and body for Email intents.
    """
    q = query.strip()
    ql = q.lower()

    # Must contain email or mail keywords
    is_email_cmd = (
        any(k in ql for k in ["send email", "send an email", "send mail", "send a mail", "mail to ", "email to ", "compose email", "write email", "dispatch email"])
        or (re.search(r"\b(?:send|compose|write|dispatch)\s+(?:an?\s+)?(?:email|mail)\b", ql))
        or (re.search(r"\b(?:email|mail)\s+(?:to\s+)?[\w\.-]+@[\w\.-]+\.\w+", ql))
    )
    if not is_email_cmd:
        return None

    cleaned = re.sub(r"^(?:neura\s+|can\s+you\s+|could\s+you\s+|please\s+|i\s+want\s+to\s+|now\s+)+", "", q, flags=re.IGNORECASE).strip()

    # 1. Sender extraction (e.g., "from abc@xyz.com")
    from_email = None
    from_match = re.search(r"\bfrom\s+([a-zA-Z0-9_\.-]+@[a-zA-Z0-9_\.-]+\.[a-zA-Z0-9]+)\b", cleaned, re.IGNORECASE)
    if from_match:
        from_email = from_match.group(1).strip()
        cleaned = cleaned[:from_match.start()] + " " + cleaned[from_match.end():]

    # 2. Subject extraction (e.g., "with subject <subject> saying <body>" or "subject: <subject>")
    subject = None
    subj_match = re.search(r"(?:with\s+)?subject\s+(?:is\s+|:\s*)?([^\n,]+?)(?:\s+(?:body|saying|that|with\s+body|telling|:)\s+|$)", cleaned, re.IGNORECASE)
    if subj_match:
        subject = subj_match.group(1).strip()
        cleaned = cleaned[:subj_match.start()] + " " + cleaned[subj_match.end():]

    # 3. Recipient & Body extraction
    recipient = ""
    body = ""

    # Check for direct email regex in cleaned query
    email_in_query = re.search(r"([a-zA-Z0-9_\.-]+@[a-zA-Z0-9_\.-]+\.[a-zA-Z0-9]+)", cleaned)
    if email_in_query:
        recipient = email_in_query.group(1).strip()
        after_email = cleaned[email_in_query.end():].strip()
        after_email = re.sub(r"^(?:saying\s+that|saying|that|body\s*:|body|with\s+message|telling\s+(?:him|her)|:)\s*", "", after_email, flags=re.IGNORECASE).strip()
        body = after_email
    else:
        # Recipient is a contact name following "to <name>"
        to_match = re.search(r"\bto\s+([^\s:,]+(?:\s+[^\s:,]+)?)\s*(?:saying\s+that|saying|that|body\s*:|body|with\s+message|telling\s+(?:him|her)|:)?\s*(.*)", cleaned, re.IGNORECASE)
        if to_match:
            recipient = to_match.group(1).strip()
            body = to_match.group(2).strip()

    if recipient or is_email_cmd:
        return {
            "recipient": recipient,
            "sender": from_email,
            "subject": subject,
            "body": body
        }

    return None

def route_intent(query: str) -> Tuple[str, Dict[str, Any]]:
    """
    Analyzes raw input text and returns (IntentType, metadata_dict).
    """
    q = query.strip().lower()
    if not q:
        return IntentType.CONVERSATION, {}

    # Exit (only full exit phrases, excluding specific workspace/app/window exits)
    is_assistant_exit = (
        q in ['exit', 'quit', 'bye', 'goodbye', 'good bye', 'good night']
        or re.search(r"^(?:good\s*bye|bye|good\s*night)\b", q)
        or (re.search(r"\b(?:exit|quit)\s+(?:neura|assistant|system|program|application)\b", q))
    ) and not any(k in q for k in ['workspace', 'office', 'task', 'monitor', 'app', 'browser', 'tab', 'window', 'popup'])

    if is_assistant_exit:
        return IntentType.EXIT, {}

    # Emotional State / Mood Support (when not asking for a specific command like joke or music directly)
    if any(m in q for m in ['bored', 'feeling bored', 'i am bored', "i'm bored", 'feeling tired', 'i am tired', 'feeling sad', 'i am sad', 'feeling stressed']):
        if not any(k in q for k in ['joke', 'music', 'song', 'play']):
            mood = "bored"
            if "tired" in q:
                mood = "tired"
            elif "sad" in q:
                mood = "sad"
            elif "stressed" in q:
                mood = "stressed"
            return IntentType.MOOD_SUPPORT, {"mood": mood}

    # Memory operations
    if any(phrase in q for phrase in ['clear memory', 'reset memory', 'wipe memory', 'forget everything']):
        return IntentType.MEMORY_CLEAR, {}

    # 0. Compound Screen / Background Permission with Task or Follow-up Action
    # e.g., "by taking screen permission i want to perform some tasks and ask what happens in the screen and at the backgroud. make setup all these"
    # or "take screen permission and tell me what is on the screen"
    # or "with screen permission click the first link"
    perm_compound_match = re.search(
        r"^(?:by\s+)?(?:taking|take|grant|granting|allow|allowing|enable|enabling|give|giving|with|after\s+taking)\s+(?:the\s+)?(?:screen\s+and\s+background\s+permission[s]?|background\s+and\s+screen\s+permission[s]?|screen\s+permission[s]?|background\s+permission[s]?|screen\s+access|background\s+access|permission[s]?\s+for\s+screen(?:\s+and\s+background)?)\s*(?:[,;]|\s+and|\s+then|\s+to|\s+i\s+want\s+to|\s+please)?\s*(.*)$",
        q,
        re.IGNORECASE
    )
    if perm_compound_match:
        remainder = perm_compound_match.group(1).strip()
        remainder_cleaned = re.sub(
            r"^(?:and\s+|then\s+|to\s+|i\s+want\s+to\s+(?:perform\s+some\s+tasks\s+and\s+)?|i\s+want\s+to\s+|perform\s+some\s+tasks\s+and\s+|please\s+|ask\s+)+",
            "",
            remainder,
            flags=re.IGNORECASE
        ).strip()
        remainder_cleaned = re.sub(r"[,\.]?\s*make\s+setup\s+all\s+(?:of\s+)?these.*$", "", remainder_cleaned, flags=re.IGNORECASE).strip()
        if remainder_cleaned:
            sub_intent, sub_meta = route_intent(remainder_cleaned)
            sub_meta["permission_granted"] = True
            return sub_intent, sub_meta

    comm_compound_match = re.search(
        r"^(?:by\s+)?(?:taking|take|grant|granting|allow|allowing|enable|enabling|give|giving|with|after\s+taking)\s+(?:the\s+)?(?:email\s+(?:and\s+)?(?:messaging|message)\s+permission[s]?|(?:messaging|message)\s+(?:and\s+)?email\s+permission[s]?|permission[s]?\s+to\s+send\s+(?:any\s+)?(?:email|message|whatsapp)(?:\s+or\s+(?:email|message|whatsapp))?)\s*(?:[,;]|\s+and|\s+then|\s+to|\s+i\s+want\s+to|\s+please)?\s*(.*)$",
        q,
        re.IGNORECASE
    )
    if comm_compound_match:
        remainder = comm_compound_match.group(1).strip()
        remainder_cleaned = re.sub(
            r"^(?:and\s+|then\s+|to\s+|i\s+want\s+to\s+|please\s+)+",
            "",
            remainder,
            flags=re.IGNORECASE
        ).strip()
        if remainder_cleaned:
            sub_intent, sub_meta = route_intent(remainder_cleaned)
            sub_meta["permission_granted"] = True
            return sub_intent, sub_meta

    # Email and Messaging Permissions (standalone grant/revoke)
    has_comm_perm_phrase = any(p in q for p in [
        'permission to send any email or message', 'permission to send email or message',
        'permission to send any email', 'permission to send any message',
        'give permission to send any email or message', 'give permission to send email or message',
        'give permission to send email', 'give permission to send message',
        'give permission to send any email', 'give permission to send any message',
        'grant permission to send email or message', 'grant permission to send any email or message',
        'grant permission to send email', 'grant permission to send message',
        'permission to send email', 'permission to send message', 'email permission', 'message permission',
        'messaging permission', 'whatsapp permission', 'permission to send whatsapp',
        'allow sending email', 'allow sending message', 'allow sending emails and messages',
        'allow email and message', 'allow email and messages', 'grant email and message permission',
        'allow email and whatsapp', 'whatsapp and email permission'
    ])
    if has_comm_perm_phrase:
        is_revoke = any(w in q for w in ['stop', 'disable', 'revoke', 'deny', "don't", "dont"])
        if is_revoke:
            return IntentType.SYSTEM_PERMISSION, {"action": "revoke", "permission_type": "email_messaging"}
        return IntentType.SYSTEM_PERMISSION, {"action": "grant", "permission_type": "email_messaging"}

    # WhatsApp Messaging Intent
    wa_details = _extract_whatsapp_details(query)
    if wa_details:
        return IntentType.COMMUNICATION_WHATSAPP, wa_details

    # Email Sending Intent
    email_details = _extract_email_details(query)
    if email_details:
        return IntentType.COMMUNICATION_EMAIL, email_details

    # -------------------------------------------------------------------------
    # Agent Workspace / 3D Virtual Office - Open & Close
    # Handles full workspace popup and Neura Optics 3D facility
    # Note: Check CLOSE first so commands like "close agent workspace" are not
    # intercepted by "agent workspace" open patterns.
    # -------------------------------------------------------------------------
    workspace_close_patterns = [
        r"\b(?:close|hide|exit|dismiss|shut|leave)\s+(?:the\s+)?(?:3d\s+)?(?:agent\s+)?(?:workspace|office|facility|lab|popup|visuali[sz]ation|visual|visualizer)\b",
        r"\b(?:back|return|go\s+back)\s+to\s+(?:the\s+)?(?:main\s+(?:screen|hud|view|display)|hud|camera|cam\s+view)\b",
        r"\b(?:close|dismiss|exit)\s+(?:the\s+)?popup\b",
        r"\bclose\s+(?:that\s+one|that|it|this)\b",
    ]
    if any(re.search(pat, q) for pat in workspace_close_patterns) or any(p in q for p in [
        'close agent workspace', 'close the agent workspace', 'close workspace', 'close the workspace',
        'hide agent workspace', 'hide workspace', 'exit agent workspace', 'exit workspace',
        'leave agent workspace', 'leave workspace', 'dismiss agent workspace', 'dismiss workspace',
        'close agent office', 'close the agent office', 'close office', 'close the office',
        'hide agent office', 'hide office', 'exit office', 'exit agent office', 'close 3d office',
        'hide 3d office', 'close the 3d office', 'hide the 3d office',
        'close visualization', 'close the visualization', 'hide visualization', 'hide the visualization',
        'close visualisation', 'close the visualisation', 'hide visualisation',
        'close 3d visualization', 'close 3d visual', 'hide 3d visualization', 'hide 3d visual',
        'close 3d visualisation', 'hide 3d visualisation',
        'close 3d visualization of the agent works', 'close 3d visualizer', 'close agent visualizer',
        'back to hud', 'return to hud', 'go back to hud',
        'back to main screen', 'return to main screen', 'go back to main screen',
        'back to main view', 'return to main view',
        'close popup', 'close the popup', 'exit popup', 'dismiss popup',
        'close that one', 'close that', 'show camera', 'switch to camera', 'back to camera'
    ]):
        return IntentType.AGENT_OFFICE_CLOSE, {}

    workspace_open_patterns = [
        r"\b(?:open|show|display|launch|view|switch\s+to|take\s+me\s+to)\s+(?:me\s+)?(?:the\s+)?(?:3d\s+)?(?:agent\s+)?(?:workspace|office|facility|lab|visuali[sz]ation|visual|visualizer)\b",
        r"\b(?:show|view)\s+(?:me\s+)?(?:what\s+the\s+agents\s+are\s+doing|agents\s+at\s+work|the\s+agent\s+works?)\b",
        r"\b(?:agent|3d)\s+workspace\b",
        r"\b(?:agent|3d)\s+office\b",
    ]
    if (any(re.search(pat, q) for pat in workspace_open_patterns) or any(p in q for p in [
        'open agent workspace', 'show agent workspace', 'open workspace', 'show workspace',
        'open the agent workspace', 'show the agent workspace', 'open the workspace', 'show the workspace',
        'open 3d workspace', 'show 3d workspace', 'display workspace', 'launch workspace',
        'open agent office', 'show agent office', 'open office', 'show office',
        'open the office', 'show the office', 'open 3d office', 'show 3d office',
        'open the 3d office', 'show the 3d office', 'open agent facility', 'show agent facility',
        'open agent lab', 'show agent lab', 'show agent visualization', 'open agent visualization',
        'show agent visualisation', 'open agent visualisation',
        'show 3d visualization', 'open 3d visualization', 'show the 3d visualization', 'open the 3d visualization',
        'show 3d visualisation', 'open 3d visualisation', 'show the 3d visualisation', 'open the 3d visualisation',
        'show 3d visualization of the agent works', 'show 3d visualization of agent',
        'show 3d visualisation of the agent works', 'show agent visualizer', 'open agent visualizer',
        '3d visualization of the agent', 'show 3d agent', 'open 3d agent',
        'show me what the agents are doing', 'show agents at work', 'agent workspace'
    ])) and not any(neg in q for neg in ['close', 'hide', 'exit', 'dismiss', 'shut', 'leave', 'back', 'return']):
        return IntentType.AGENT_OFFICE_SHOW, {}

    # Multi-Agent Subsystem: Live Terminal Testing View Toggle
    if any(p in q for p in [
        'close terminal view', 'hide terminal view', 'close live terminal', 'hide live terminal',
        'close the live terminal', 'close the terminal view', 'hide the live terminal',
        'close terminal', 'hide terminal', 'exit terminal'
    ]):
        return IntentType.AGENT_TERMINAL_VIEW_CLOSE, {}

    if any(p in q for p in [
        'show live terminal', 'open live terminal', 'show terminal view', 'open terminal view',
        'show the live terminal', 'open the live terminal', 'show terminal testing', 'open terminal testing',
        'view live terminal', 'display live terminal', 'see live terminal', 'show terminal', 'open terminal'
    ]) and not any(p in q for p in ['close', 'hide', 'exit', 'dont', "don't"]):
        return IntentType.AGENT_TERMINAL_VIEW_SHOW, {}

    # Multi-Agent Subsystem: Task Status / "What are you doing?" / Testing Status
    if any(phrase in q for phrase in [
        'what are you doing', 'what are you working on', 'what are your active tasks',
        'what tasks are running', 'show active tasks', 'active tasks', 'current tasks',
        'task status', 'agent status', 'show task status', 'what is running',
        'how is the test going', 'how is testing going', 'how is the testing',
        'test status', 'testing status', 'is the test finished', 'is testing finished',
        'is testing done', 'is the test done', 'check test status', 'check testing status',
        'how is the project test going', 'how is testing progressing'
    ]):
        return IntentType.AGENT_STATUS, {}

    # Multi-Agent Subsystem: Full-Screen Autonomous Computer Use (Gemini & Claude style)
    if any(p in q for p in [
        'take full screen access', 'take full-screen access', 'full screen access',
        'full-screen access', 'computer use', 'take screen access to perform',
        'take screen access and perform', 'screen automation task', 'take full access of the screen',
        'take access of the screen', 'automate task on screen', 'automation task on screen',
        'automation task', 'perform a automation task', 'perform an automation task',
        'perform automation task', 'screen automation'
    ]) or re.search(r"\b(?:take\s+full\s+screen\s+access|take\s+(?:the\s+)?full\s+access\s+of\s+the\s+screen|automate\s+(?:task\s+)?on\s+screen|automation\s+task\s+on\s+screen)\b", q):
        goal = query
        for p in [
            'take full screen access as like gemini or claude does',
            'take full screen access as like gemini or claude',
            'take full screen access and', 'take full screen access to',
            'take full access of the screen and', 'take full access of the screen to',
            'take full screen access', 'take screen access and', 'take screen access to',
            'computer use:', 'computer use'
        ]:
            if p in goal.lower():
                idx = goal.lower().find(p) + len(p)
                sub_goal = goal[idx:].strip(" :,-")
                if sub_goal:
                    goal = sub_goal
                break
        return IntentType.AGENT_COMPUTER_USE, {"goal": goal}

    # Multi-Agent Subsystem: Full Vulnerability & Error Audit with .doc Report Generation
    has_doc_request = bool(re.search(r"\b(?:create|generate)\s+(?:a\s+)?\.?doc\s+(?:file|report)\b", q)) or any(d in q for d in ['doc file', '.doc file', '.doc report', 'report.doc', 'audit doc'])
    has_dual_audit = ('vulnerabilit' in q and ('error' in q or 'logging' in q or 'audit' in q))

    if has_doc_request or (has_dual_audit and any(r in q for r in ['report', 'doc', 'email', 'voice', 'generate', 'create'])):
        force_email = any(e in q for e in ['email', 'by email', 'via email', 'mail'])
        return IntentType.AGENT_FULL_AUDIT_REPORT, {"force_email": force_email}

    # Multi-Agent Subsystem: Error Logging, Auditing & Diagnostic Interpretation
    if any(p in q for p in [
        'checking the logging, auditing and understanding the errors',
        'checking the logging, auditing and understanding',
        'checking the logging', 'checking logging',
        'audit error logs', 'audit errors', 'audit logging and errors',
        'audit logging and understand errors', 'audit logging', 'understand the errors',
        'understand errors and report', 'understand errors', 'scan error logs',
        'diagnose error logs', 'error log audit', 'system error audit', 'check error logs'
    ]) or re.search(r"\b(?:check|audit|scan|understand)\s+(?:the\s+)?(?:error\s+logs?|logging|exceptions?)\b", q):
        return IntentType.AGENT_ERROR_AUDIT, {}

    # Multi-Agent Subsystem: Automated Project Vulnerability Scanning
    if any(p in q for p in [
        'check vulnerabilities', 'check vulnerability', 'vulnerability scan', 'vulnerability check',
        'checking vulnerabilities', 'security audit', 'scan vulnerabilities', 'check security flaws',
        'scan for vulnerabilities', 'find vulnerabilities', 'major vulnerabilities',
        'tell major vulnerabilities', 'only major vulnerabilities', 'major security vulnerabilities',
        'major vulnerabilities only', 'only the major vulnerabilities'
    ]) or re.search(r"\b(?:check|scan|audit|find|tell|show|report)\s+(?:only\s+)?(?:the\s+)?(?:major\s+)?vulnerabilit\w*\b", q):
        return IntentType.AGENT_VULNERABILITY_SCAN, {}

    # Multi-Agent Subsystem: Project Terminal Test Commands Advisor (Ollama gemma3:4b)
    wants_test_commands = (
        re.search(
            r"\b(?:terminal|cli|shell|powershell|cmd|run|testing)\s+commands?\b.*\b(?:test|testing|verify|check|project|code|app)\b"
            r"|\bcommands?\s+(?:to\s+)?(?:test|verify|run\s+tests\s+on)\b",
            q,
        )
        or any(p in q for p in [
            "terminal commands to test", "terminal command to test", "commands to test",
            "command to test", "how to test this project in terminal", "test commands for"
        ])
    )
    if wants_test_commands:
        cmd_meta: Dict[str, Any] = {"from_screen": False, "target_type": "project", "target_name": "current_project"}
        is_screen_open = any(p in q for p in [
            "on screen", "on the screen", "on my screen", "opened", "open project",
            "current project", "this project", "you can see"
        ])
        if is_screen_open:
            cmd_meta["from_screen"] = True
            if "screen" in q or "opened" in q or "open project" in q:
                cmd_meta["target_type"] = "screen"
                cmd_meta["target_name"] = "screen_project"

        named_cmd_proj = (
            re.search(r"\b(?:project|repo|app)\s+['\"]?([a-zA-Z0-9_\-]+)['\"]?", query, flags=re.IGNORECASE)
            or re.search(r"\btest\s+([a-zA-Z0-9_\-]+)\s+project\b", query, flags=re.IGNORECASE)
            or re.search(r"\bfor\s+([a-zA-Z0-9_\-]+)\s+project\b", query, flags=re.IGNORECASE)
        )
        if named_cmd_proj:
            cand = named_cmd_proj.group(1).strip()
            if cand.lower() not in {"this", "the", "my", "a", "current", "opened", "open", "screen", "in", "on", "to"}:
                cmd_meta["target_type"] = "named_project"
                cmd_meta["target_name"] = cand
                cmd_meta["from_screen"] = False
        return IntentType.AGENT_PROJECT_TEST_COMMANDS, cmd_meta

    # Multi-Agent Subsystem: Project Bug Discovery & Code Audit (Static + Ollama gemma3:4b)
    wants_find_bugs = (
        re.search(
            r"\b(?:find|detect|check|scan|locate|identify|list|show|analyze|analyse)\s+(?:all\s+|the\s+|any\s+)?(?:bugs?|defects?|errors?|issues?)\b"
            r"(?:\s+(?:in|on|of|for)\s+(?:(?:the|this|my|current|opened|open|active)\s+)?(?:[\w\-]+\s+)?(?:project|codebase|code|app|repo|repository|file))?",
            q,
        )
        and any(ctx_w in q for ctx_w in [
            "bug", "bugs", "defect", "defects", "project", "codebase", "code", "opened", "current", "repo", "file"
        ])
        and not any(w in q for w in ["website", "url", "http", "browser", "error log", "error logs"])
    )
    if wants_find_bugs:
        bug_meta: Dict[str, Any] = {"from_screen": False, "target_type": "project", "target_name": "current_project"}
        is_screen_open = any(p in q for p in [
            "on screen", "on the screen", "on my screen", "opened", "open project",
            "current project", "this project", "you can see"
        ])
        if is_screen_open:
            bug_meta["from_screen"] = True
            if "screen" in q or "opened" in q or "open project" in q:
                bug_meta["target_type"] = "screen"
                bug_meta["target_name"] = "screen_project"

        file_match = re.search(r"\b([a-zA-Z0-9_\-]+\.(?:py|js|ts|jsx|tsx|html|css|json))\b", query, flags=re.IGNORECASE)
        if file_match:
            bug_meta["target_type"] = "file"
            bug_meta["target_name"] = file_match.group(1).strip()
        else:
            named_bug_proj = (
                re.search(r"\b(?:in|of|for)\s+(?:project\s+)?['\"]?([a-zA-Z0-9_\-]+)['\"]?(?:\s+project)?\s*$", query, flags=re.IGNORECASE)
                or re.search(r"\bproject\s+['\"]?([a-zA-Z0-9_\-]+)['\"]?", query, flags=re.IGNORECASE)
            )
            if named_bug_proj:
                cand = named_bug_proj.group(1).strip()
                if cand.lower() not in {
                    "project", "current", "this", "my", "the", "a", "opened", "open",
                    "screen", "code", "codebase", "app", "file", "bugs", "bug"
                }:
                    bug_meta["target_type"] = "named_project"
                    bug_meta["target_name"] = cand
                    bug_meta["from_screen"] = False
        return IntentType.AGENT_PROJECT_FIND_BUGS, bug_meta

    # Multi-Agent Subsystem: Comprehensive Project & File Testing Workflow
    # "Neura, test my project", "test this project", "can you please test this current project",
    # "test current project on the screen", "test current project that you can see",
    # "can you test this whatsapp bot project", "test specific file app.py", "test file neura.py", "test this file"
    is_project_test = (
        re.search(r"\b(?:test|inspect|audit|check|diagnose|debug)\s+(?:(?:can\s+you\s+|please\s+|out\s+|my\s+|this\s+|the\s+|a\s+|current\s+|active\s+|visible\s+|open\s+|screen\s+|specific\s+|particular\s+)*)(?:[\w\-]+(?:\s+[\w\-]+)*\s+)?(?:project|codebase|code|application|app|system|repo|repository|file|script|module)\b", q)
        or re.search(r"\b(?:test|inspect|audit|check|verify|run\s+tests?\s+on)\s+(?:(?:my|this|the|a|current|active|visible|open)\s+)?(?:project|code|file|script)\s+(?:on|in|from)\s+(?:the\s+|my\s+)?screen\b", q)
        or re.search(r"\b(?:test|inspect|audit|check)\s+(?:what|whatever)\s+you\s+(?:can\s+)?see\s+(?:on\s+(?:the\s+|my\s+)?screen)?\b", q)
        or re.search(r"\b(?:test|inspect|audit|check)\s+(?:current\s+project|project\s+on\s+screen|project\s+on\s+the\s+screen|project\s+that\s+you\s+can\s+see)\b", q)
        or re.search(r"\b(?:test|inspect|audit|check)\s+(?:specific\s+file|file|script)\s+([a-zA-Z0-9_\-\./\\]+)\b", q)
        or re.search(r"\b(?:test|inspect|audit|check)\s+([a-zA-Z0-9_\-]+\.(?:py|js|ts|jsx|tsx|html|css|json))\b", q)
        or re.search(r"\b(?:run|start|execute|perform|do|begin)\s+(?:the\s+|all\s+|project\s+|unit\s+|code\s+)?tests?\b", q)
        or re.search(r"\b(?:start|begin|do|perform)\s+testing\b", q)
        or re.search(r"\b(?:test|inspect|audit|check|debug)\s+(?:and\s+debug\s+)?project\s+['\"]?[\w\-]+", q)
        or re.search(r"\b(?:test\s+and\s+debug|inspect\s+and\s+test)\b", q)
        or q in ['test', 'testing', 'run tests', 'run test', 'start testing', 'test it', 'test this', 'test now', 'test all', 'test everything', 'run all tests']
        or any(p in q for p in [
            'test my project', 'test this project', 'test the project', 'test project',
            'test current project', 'test the current project', 'test current project on the screen',
            'test current project that you can see', 'test project on the screen', 'test project on my screen',
            'test what you see on the screen', 'test this file', 'test the file on the screen',
            'run project tests', 'run tests on my project', 'inspect project', 'audit project',
            'test the codebase', 'test codebase', 'test code', 'run unit tests', 'run the tests',
            'test the app', 'test application', 'test system', 'test neura'
        ])
    ) and not any(k in q for k in [
        'internet', 'speed', 'voice', 'microphone', 'mic',
        'condition', 'health', 'checkup', 'status', 'hardware',
        'battery', 'ram', 'cpu', 'specs', 'performance', 'diagnostic'
    ])

    if is_project_test:
        proj_meta = {}

        # 1. Terminal Permission Cues
        terminal_affirmative = [
            'with terminal permission', 'with terminal access', 'allow terminal',
            'grant terminal', 'give terminal access', 'terminal permission granted',
            'terminal permission is granted', 'terminal access is granted',
            'terminal access granted', 'terminal access allowed', 'terminal access is allowed',
            'grant terminal access', 'give terminal permission', 'access is granted',
            'permission is granted', 'access granted', 'permission granted',
            'terminal granted', 'use terminal', 'access terminal', 'in terminal',
            'with terminal', 'terminal allowed'
        ]
        terminal_negative = [
            'without terminal', 'no terminal', 'dont access terminal', "don't access terminal",
            'deny terminal', 'no terminal access', 'without terminal access', 'deny terminal access',
            'terminal access denied', 'terminal denied', 'terminal not granted', 'terminal is not granted',
            'terminal permission denied', 'access denied', 'permission denied'
        ]
        if any(p in q for p in terminal_negative):
            proj_meta["terminal_permission_granted"] = False
        elif any(p in q for p in terminal_affirmative):
            proj_meta["terminal_permission_granted"] = True
        else:
            proj_meta["terminal_permission_granted"] = None

        # 2. Screen Inspection Flag
        is_screen = any(p in q for p in [
            'on screen', 'on the screen', 'on my screen', 'in the screen',
            'that you can see', 'you can see', 'what you see', 'visible', 'current screen',
            'see in my screen', 'see on the screen', 'see on my screen'
        ])
        proj_meta["from_screen"] = is_screen

        # 3. Detect File vs Project vs Screen Target
        file_match = re.search(r"\b(?:specific\s+file|file|script)\s+([a-zA-Z0-9_\-\./\\]+)\b", query, flags=re.IGNORECASE)
        ext_match = re.search(r"\b([a-zA-Z0-9_\-]+\.(?:py|js|ts|jsx|tsx|html|css|json|cpp|c|java|go|rs|rb|php))\b", query, flags=re.IGNORECASE)

        if file_match and not any(file_match.group(1).lower().startswith(x) for x in ['on', 'in', 'at', 'that', 'with', 'from', 'to']):
            proj_meta["target_type"] = "file"
            proj_meta["target_name"] = file_match.group(1).strip()
        elif ext_match and not any(ext_match.group(1).lower().startswith(x) for x in ['test', 'run', 'do']):
            proj_meta["target_type"] = "file"
            proj_meta["target_name"] = ext_match.group(1).strip()
        elif any(p in q for p in ['this file', 'current file', 'active file', 'the file on screen', 'the file on the screen', 'file on the screen']):
            proj_meta["target_type"] = "file"
            proj_meta["target_name"] = "current_file"
            proj_meta["from_screen"] = True
        else:
            named_proj_prefix = re.search(r"\b(?:test|inspect|audit|check|debug)\s+(?:(?:can\s+you\s+|please\s+|my\s+|this\s+|the\s+|a\s+|and\s+debug\s+)*)?project\s+['\"]?([a-zA-Z0-9_\-]+)['\"]?", query, flags=re.IGNORECASE)
            named_proj_suffix = re.search(r"\b(?:test|inspect|audit|check)\s+(?:(?:can\s+you\s+|please\s+|my\s+|this\s+|the\s+|a\s+)*)([\w\-\s]+?)\s+project\b", query, flags=re.IGNORECASE)
            
            extracted_name = None
            if named_proj_prefix:
                extracted_name = named_proj_prefix.group(1).strip()
            elif named_proj_suffix:
                extracted_name = named_proj_suffix.group(1).strip()

            if extracted_name:
                cleaned_name = re.sub(r"^(?:current|this|my|the|a|active|visible)\s*", "", extracted_name, flags=re.IGNORECASE).strip()
                ignore_project_names = {"", "current", "this", "my", "the", "a", "with", "without", "that", "which", "now", "here", "please", "can", "you", "code"}
                if cleaned_name and cleaned_name.lower() not in ignore_project_names:
                    proj_meta["target_type"] = "named_project"
                    proj_meta["target_name"] = cleaned_name
                elif is_screen:
                    proj_meta["target_type"] = "screen"
                    proj_meta["target_name"] = "screen_project"
                else:
                    proj_meta["target_type"] = "project"
                    proj_meta["target_name"] = "current_project"
            elif is_screen:
                proj_meta["target_type"] = "screen"
                proj_meta["target_name"] = "screen_project"
            else:
                proj_meta["target_type"] = "project"
                proj_meta["target_name"] = "current_project"

        return IntentType.AGENT_PROJECT_TEST, proj_meta

    # Multi-Agent Subsystem: Multi-Agent Failure Investigation & Diagnostic
    # "find out why my project is failing", "why is my project crashing", "check what's wrong with my project"
    if any(p in q for p in [
        'why my project is failing', 'why is my project failing', 'find out why my project is failing',
        'why is my project crashing', 'find out why my project crashed', 'diagnose my project',
        'debug my project', "check what's wrong with my project", "check whats wrong with my project",
        'what is wrong with my project', 'investigate project failure'
    ]):
        return IntentType.AGENT_PROJECT_DIAGNOSTIC, {}

    # Multi-Agent Subsystem: Background Process & Task Monitoring
    # "monitor this task", "start my model training and monitor it", "monitor my model training"
    if any(p in q for p in [
        'stop monitoring', 'stop monitor', 'cancel monitoring', 'end monitoring'
    ]):
        return IntentType.AGENT_MONITOR_STOP, {}

    if any(p in q for p in [
        'monitor this task', 'monitor the task', 'monitor my task', 'start monitoring',
        'monitor training', 'monitor my model training', 'monitor this process',
        'monitor background task', 'monitor the process', 'monitor this job'
    ]) or re.search(r"\b(?:start|run)\s+.*?\s+and\s+monitor\s+it\b", q) or re.search(r"\bmonitor\s+(?:this|the|my)?\s*(?:training|process|task|job|build)\b", q):
        cmd = None
        # Extract command if specified, e.g. "start my model training and monitor it"
        if "model training" in q or "training" in q:
            cmd_name = "Model Training"
        else:
            cmd_name = "Background Task"
        return IntentType.AGENT_MONITOR_START, {"name": cmd_name}

    # Multi-Agent Subsystem: Reusable Skill Learning
    # "learn this workflow", "learn this skill", "create a skill for"
    if any(p in q for p in [
        'learn this workflow', 'learn the workflow', 'learn workflow',
        'learn this skill', 'learn repetitive workflow', 'learn repeated workflow',
        'create a skill for', 'learn a skill'
    ]):
        skill_name_match = re.search(r"(?:for|named|called)\s+([a-zA-Z0-9_\-\s]+)$", q)
        skill_name = skill_name_match.group(1).strip() if skill_name_match else "learned_workflow"
        return IntentType.AGENT_SKILL_LEARN, {"name": skill_name}

    if any(p in q for p in ['run skill', 'execute skill', 'start skill']):
        skill_name_match = re.search(r"(?:skill)\s+([a-zA-Z0-9_\-]+)$", q)
        skill_name = skill_name_match.group(1).strip() if skill_name_match else ""
        return IntentType.AGENT_SKILL_RUN, {"name": skill_name}

    # Multi-Agent Subsystem: Visual Screen and Terminal Error Inspection
    if any(p in q for p in [
        'inspect screen errors', 'check terminal errors', 'check screen for errors',
        "what's wrong on my screen", 'what is wrong on my screen', 'scan screen for errors'
    ]):
        return IntentType.AGENT_SCREEN_INSPECT, {}

    # Dual Screen and Background Activity Inspection
    has_screen_kw = any(w in q for w in ['screen', 'display', 'desktop', 'monitor', 'foreground'])
    has_bg_kw = any(w in q for w in ['background', 'backgroud', 'back ground'])
    if (has_screen_kw and has_bg_kw) or any(phrase in q for phrase in [
        'screen and background', 'background and screen',
        'what happens in the screen and at the background',
        'what is happening in the screen and at the background',
        'what happens on the screen and in the background',
        'what is happening on screen and in the background',
        'what happens on screen and at the background'
    ]):
        return IntentType.SYSTEM_SCREEN_AND_BACKGROUND_STATUS, {}

    # Background Activity Inspection
    if any(phrase in q for phrase in [
        'what happens at the background', 'what happens in the background',
        'what is happening in the background', 'what is happening at the background',
        "what's happening in the background", "what's happening at the background",
        'what is running in the background', "what's running in the background",
        'what is running at the background', "what's running at the background",
        'what background apps are running', 'what apps are in the background',
        'what is working in the background', 'what is happening in background',
        'check background tasks', 'check background activity', 'check the background',
        'background activity', 'background status', 'background tasks',
        'what processes are in the background', 'show background processes',
        'show background activity', 'what is going on in the background',
        'what is on the background', "what's on the background"
    ]) or (has_bg_kw and any(w in q for w in ['running', 'happening', 'happens', 'tasks', 'activity', 'status', 'apps', 'processes', 'going on', 'what'])):
        return IntentType.SYSTEM_BACKGROUND_STATUS, {}

    # Terminal Permissions (standalone grant/revoke)
    has_terminal_perm_phrase = any(p in q for p in [
        'terminal permission', 'terminal access', 'take terminal permission', 'take terminal access',
        'allow terminal access', 'grant terminal access', 'allow terminal permission', 'grant terminal permission',
        'give terminal access', 'give terminal permission'
    ])
    if has_terminal_perm_phrase:
        is_revoke = any(w in q for w in ['stop', 'disable', 'revoke', 'deny', 'no', 'without'])
        action = "revoke" if is_revoke else "grant"
        return IntentType.SYSTEM_PERMISSION, {"action": action, "permission_type": "terminal"}

    # Screen and Background Work Permissions (standalone grant/revoke or compound screen inspection)
    has_perm_phrase = any(p in q for p in [
        'screen permission', 'screen access', 'background permission', 'background work permission',
        'background work', 'take screen permission', 'take the screen permission', 'take my screen permission',
        'allow screen access', 'grant screen access', 'allow screen permission', 'grant screen permission',
        'take background permission', 'take background work permission', 'grant background permission',
        'grant background work permission', 'allow background work', 'enable background work',
        'skin permission', 'skin access', 'take my skin permission', 'take skin permission'
    ])
    if has_perm_phrase:
        is_revoke = any(w in q for w in ['stop', 'disable', 'revoke', 'deny'])
        if is_revoke:
            return IntentType.SYSTEM_PERMISSION, {"action": "revoke"}

        # Check if user also asked to see, read, summarize or inspect screen in the same command
        if any(w in q for w in ['see', 'written', 'read', 'summarize', 'summary', 'context', 'tell me what', 'what is on', 'look', 'what can you see']):
            screen_mode = "read_text" if any(w in q for w in ['written', 'read', 'text', 'hair']) else ("summarize" if any(w in q for w in ['summarize', 'summary', 'context']) else "describe")
            return IntentType.SCREEN_DESCRIBE, {"mode": screen_mode, "query": query.strip(), "permission_granted": True}

        return IntentType.SYSTEM_PERMISSION, {"action": "grant"}

    if any(phrase in q for phrase in ['what do you know about me', 'show my memory', 'what are my preferences', 'my profile']):
        return IntentType.MEMORY_INSPECT, {}

    # Explicit remember command
    if any(q.startswith(p) for p in ['remember this', 'remember that', 'remember:', 'remember ']) or any(p in q for p in ["don't forget that", "dont forget that", "store this in memory", "keep in mind that"]):
        note = q
        for prefix in ['remember this is', 'remember this:', 'remember this', 'remember that', 'remember:', 'remember', "don't forget that", "dont forget that", "keep in mind that"]:
            if note.startswith(prefix):
                note = note[len(prefix):].strip(" :,-")
                break
        return IntentType.MEMORY_REMEMBER, {"note": note}

    # Context memory queries (mood, feelings, weather query recall, explicit notes recall)
    if any(phrase in q for phrase in [
        'what did i tell you to remember', 'what did i ask you to remember', 'do you remember what i told you',
        'what is in your fixed memory', 'check fixed memory', 'show fixed memory',
        'how am i feeling', 'how do i feel', 'what is my mood', "what's my mood", 'am i bored', 'did i say i am bored',
        'what weather did i ask', 'what was the weather i asked',
    ]):
        return IntentType.MEMORY_CONTEXT_QUERY, {"query": q}

    # Clear conversation
    if any(phrase in q for phrase in ['clear conversation', 'reset conversation', 'clear chat', 'new chat']):
        return IntentType.MEMORY_RESET_CONVERSATION, {}

    # Local diagnostics
    if any(phrase in q for phrase in [
        'network speed', 'internet speed', 'internet connection speed',
        'wifi speed', 'wi-fi speed', 'check my internet', 'check the internet',
        'how fast is my internet', 'download speed', 'upload speed',
        'check my network', 'network performance', 'internet performance',
    ]):
        return IntentType.SYSTEM_NETWORK_SPEED, {}

    # System Condition & Performance Checkup
    if any(phrase in q for phrase in [
        'system condition', 'system status', 'computer condition',
        'computer status', 'pc condition', 'pc status', 'system health',
        'cpu usage', 'ram usage', 'memory usage', 'disk usage',
        'how is my system', 'how is my computer',
        'system checkup', 'checkup system', 'system condition checkup',
        'checkup the system', 'checkup on the system', 'check system condition',
        'check the system condition', 'check my system condition', 'pc checkup',
        'computer checkup', 'system health checkup', 'check system health',
        'system performance', 'check system performance', 'system performance checkup',
        'run system checkup', 'perform system checkup', 'do a system checkup',
        'how is the system condition', 'what is the condition of my system',
        'what is my system condition', 'condition of my system', 'condition of the system',
        'hardware status', 'hardware condition', 'system diagnostic', 'diagnose system',
    ]) or (
        any(k in q for k in ['system', 'pc', 'computer', 'laptop'])
        and any(c in q for c in ['condition', 'checkup', 'performance', 'health'])
    ) or (
        any(term in q for term in ['cpu', 'ram', 'processor', 'battery', 'disk', 'gpu'])
        and any(term in q for term in ['usage', 'status', 'condition', 'health', 'how', 'check', 'tell', 'checkup', 'performance'])
    ):
        return IntentType.SYSTEM_CONDITION, {}

    # Desktop Automation - Screenshot
    if any(s in q for s in ['take a screenshot', 'take screenshot', 'capture screen', 'screenshot']):
        return IntentType.DESKTOP_SCREENSHOT, {}

    # ==========================================
    # Screen Vision Intents
    # ==========================================

    # 1. Screen Describe / Reading / Content Awareness / Summarization
    is_screen_query = False
    screen_mode = "describe"

    screen_phrases = [
        'what happens in the screen', 'what happens on the screen', 'what happens on screen',
        'what is happening in the screen', 'what is happening on the screen', 'what is happening on screen',
        "what's happening on the screen", "what's happening in the screen", "what's happening on screen",
        'what is going on on my screen', 'what is going on in the screen', 'what is going on on screen',
        'what is currently open on my screen', 'what is open on my screen', "what's open on my screen",
        'what is on my screen', "what's on my screen", 'what is on the screen', "what's on the screen",
        'what is on screen', "what's on screen", 'what is currently on the screen',
        'what is this page about', "what's this page about", 'what is on this page', "what's on this page",
        'describe my screen', 'describe the screen', 'describe what you see', 'describe what is on screen',
        'read my screen', 'read the screen', 'read the text', 'read text on screen', 'read what is written',
        'read what is on screen', 'read what is on the screen', 'read what you see', 'read the context',
        'read screen context', 'read context',
        'what do you see on my screen', 'what can you see on my screen', 'scan screen and describe',
        'what can you see now', 'what do you see now', 'what can you see', 'what do you see',
        'tell me what you see', 'tell me what can you see', 'tell me what is on the screen', 'tell me what is on screen',
        'can you tell me what can you see', 'can you tell me what you see', 'can you see now', 'can you see the screen',
        'can you see my screen', 'can you see what is on the screen', 'can you see what is on screen',
        'what are you seeing', 'what can be seen',
        'what is written on hair', 'what is written on here', 'what is written here', 'what is written on screen',
        'what is written on the screen', 'what is written in this window', 'what is written on the page',
        'what is written', "what's written here", "what's written on screen", "what's written",
        'what text is on screen', 'what text is written', 'tell me what is written',
        'summarize this page', 'summarize current screen', 'summarize the screen', 'summarize my screen',
        'summarize what you see', 'summarize what is on the screen', 'summarize what is on screen',
        'summarize what is written', 'summarize screen context', 'summarize context',
        'check the screen', 'check my screen', 'inspect the screen', 'inspect my screen',
        'look at my screen', 'look at the screen'
    ]

    if any(phrase in q for phrase in screen_phrases):
        is_screen_query = True
    elif (
        re.search(r"\b(?:what|tell me|can you tell me|read|summarize)\b.*\b(?:see|written|reading|screen|display)\b", q)
        and not any(w in q for w in ["youtube", "google search", "wikipedia", "calculator", "weather", "volume", "brightness", "security", "vulnerab", "website", "web site", "webpage"])
    ):
        is_screen_query = True

    # Ensure website security and website analysis inquiries route to WEBSITE_ANALYSIS, not SCREEN_DESCRIBE
    if is_screen_query and any(w in q for w in ["security", "vulnerab", "website", "web site", "webpage", "checkup codes", "website features"]):
        is_screen_query = False

    if is_screen_query:
        if any(w in q for w in ['written', 'read', 'text', 'hair']):
            screen_mode = "read_text"
        elif any(w in q for w in ['summarize', 'summary', 'context']):
            screen_mode = "summarize"
        else:
            screen_mode = "describe"
        return IntentType.SCREEN_DESCRIBE, {"mode": screen_mode, "query": query.strip()}

    # 2. Compound Scroll & Action: e.g. "scroll down and open the third result"
    scroll_compound = re.search(r"scroll\s+(down|up|bottom|top)\s+(?:and\s+)?(?:then\s+)?(open|click|play)\s+(?:the\s+)?(.+)", q, re.IGNORECASE)
    if scroll_compound:
        return IntentType.SCREEN_SCROLL, {
            "direction": scroll_compound.group(1).lower(),
            "then_action": scroll_compound.group(2).lower(),
            "then_target": scroll_compound.group(3).strip()
        }

    # 3. Screen Typing: e.g. "type Python into search box"
    screen_type_match = re.search(r"^(?:please\s+)?type\s+(.+?)\s+(?:in|into|on)\s+(?:the\s+)?(.+)$", q, re.IGNORECASE)
    if screen_type_match and any(fld in screen_type_match.group(2).lower() for fld in ["box", "field", "input", "bar", "text", "search"]):
        return IntentType.SCREEN_TYPE, {
            "text": screen_type_match.group(1).strip(),
            "target": screen_type_match.group(2).strip()
        }

    # 4. Screen Play: e.g. "play the second song", "play the third video", "play any mix", "play mix"
    screen_play_match = re.match(
        r"^(?:please\s+)?play\s+(?:the\s+|a\s+|an\s+|any\s+)?(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|sixth|6th|seventh|7th|eighth|8th|ninth|9th|tenth|10th|\d+)?\s*(video|song|track|item|card|one|mix|mixes)$",
        q,
        re.IGNORECASE
    )
    if screen_play_match:
        ord_val = (screen_play_match.group(1) or "1").strip()
        item_kind = screen_play_match.group(2).strip()
        return IntentType.SCREEN_PLAY, {"target": f"{ord_val} {item_kind}"}

    # 5. Screen Open: e.g. "open the second Google search result", "open the link about Python", "open images tab", "open search bar"
    screen_open_patterns = [
        # "open the link about Python", "open link about Python"
        r"^(?:please\s+)?open\s+(?:the\s+)?link\s+about\s+(.+)$",
        # "open the second Google search result", "open the third search result"
        r"^(?:please\s+)?open\s+(?:the\s+)?(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|sixth|6th|seventh|7th|eighth|8th|ninth|9th|tenth|10th|\d+)?\s*(?:google\s+)?search\s+result$",
        # "open the second link", "open the third result"
        r"^(?:please\s+)?open\s+(?:the\s+)?(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|sixth|6th|seventh|7th|eighth|8th|ninth|9th|tenth|10th|\d+)\s+(result|link|video|song|item)$",
        # "open images tab", "open short videos tab", "open search bar", "open link description"
        r"^(?:please\s+)?open\s+(?:the\s+)?(.+?\s+tab|tab\s+.+|search\s+bar|search\s+box|link\s+description|description)$",
        # "open the Python link"
        r"^(?:please\s+)?open\s+(?:the\s+)?(.+?)\s+link$"
    ]
    for sop in screen_open_patterns:
        m = re.match(sop, q, re.IGNORECASE)
        if m:
            clean_tgt = re.sub(r"^(?:please\s+)?open\s+(?:the\s+)?", "", q, flags=re.IGNORECASE).strip()
            return IntentType.SCREEN_OPEN, {"target": clean_tgt}

    # Tab navigation / switching on screen: "switch to images tab", "go to videos tab", "select ai mode tab"
    tab_nav_match = re.match(r"^(?:please\s+)?(?:go\s+to|switch\s+to|select)\s+(?:the\s+)?(.+?\s+tab|search\s+bar|search\s+box)$", q, re.IGNORECASE)
    if tab_nav_match:
        return IntentType.SCREEN_CLICK, {"target": tab_nav_match.group(1).strip()}

    # Search bar focus / click: "focus search bar", "select search bar", "focus the search bar"
    if any(q.startswith(p) for p in ["focus search bar", "select search bar", "focus the search bar", "select the search bar"]):
        return IntentType.SCREEN_CLICK, {"target": "search bar"}

    # 6. Screen Click: e.g. "click the third video", "click the second result", "click button called Submit"
    screen_click_match = re.match(r"^(?:please\s+)?click\s+(?:on\s+)?(?:the\s+)?(.+)$", q, re.IGNORECASE)
    if screen_click_match:
        tgt = screen_click_match.group(1).strip()
        return IntentType.SCREEN_CLICK, {"target": tgt}

    # 7. Screen Scroll: "scroll down", "scroll up"
    if q in ["scroll down", "scroll up", "scroll screen down", "scroll screen up", "page down", "page up"]:
        direction = "down" if "down" in q else "up"
        return IntentType.SCREEN_SCROLL, {"direction": direction}

    # Desktop Automation - Open / Play Nth Link, Song, Video, or Result on Active Screen (1st, 2nd, 3rd, 4th, etc.)
    ordinal_map = {
        'first': 1, '1st': 1, 'top': 1, 'one': 1, '1': 1,
        'second': 2, '2nd': 2, 'two': 2, '2': 2,
        'third': 3, '3rd': 3, 'three': 3, '3': 3,
        'fourth': 4, '4th': 4, 'four': 4, '4': 4,
        'fifth': 5, '5th': 5, 'five': 5, '5': 5,
        'sixth': 6, '6th': 6, 'six': 6, '6': 6,
        'seventh': 7, '7th': 7, 'seven': 7, '7': 7,
        'eighth': 8, '8th': 8, 'eight': 8, '8': 8,
        'ninth': 9, '9th': 9, 'nine': 9, '9': 9,
        'tenth': 10, '10th': 10, 'ten': 10, '10': 10
    }
    ord_words = 'first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|sixth|6th|seventh|7th|eighth|8th|ninth|9th|tenth|10th|top|one|two|three|four|five|six|seven|eight|nine|ten'

    nth_item_patterns = [
        rf"^(?:please\s+)?(?:play|open|click|select|choose|start)\s+(?:the\s+)?({ord_words}|\d+(?:st|nd|rd|th)?)\s*(?:one|song|video|link|result|track|item)?$",
        rf"^(?:please\s+)?(?:play|open|click|select|choose|start)\s+(?:song|video|link|result|track|item|number|no\.?)\s*(?:#|no\.?)?\s*(\d+|{ord_words})$",
        rf"^(?:the\s+)?({ord_words}|\d+(?:st|nd|rd|th)?)\s+(?:one|song|video|link|result|track|item)$",
        rf"^(?:the\s+)?(second|2nd|third|3rd|fourth|4th|fifth|5th|sixth|6th|seventh|7th|eighth|8th|ninth|9th|tenth|10th)$"
    ]

    for pat in nth_item_patterns:
        nth_match = re.match(pat, q, re.IGNORECASE)
        if nth_match:
            tok = nth_match.group(1).lower()
            idx = ordinal_map.get(tok)
            if idx is None:
                num = re.search(r'\d+', tok)
                if num:
                    idx = int(num.group(0))
            if idx:
                return IntentType.DESKTOP_FIRST_LINK, {"index": idx}


    # Desktop Automation - Search In Active Tab (e.g. browser tab or active app)
    in_tab_patterns = [
        r"(?:search on this tab|search in this tab|search on their|search on there|search here)\s+(?:for\s+)?(.+)",
        r"(?:search this tab for|search tab for)\s+(.+)",
        r"search\s+(.+?)\s+(?:on this tab|in this tab|on there|on their|here)$",
    ]
    for pattern in in_tab_patterns:
        match = re.search(pattern, q)
        if match:
            term = match.group(1).strip()
            return IntentType.DESKTOP_SEARCH_IN_TAB, {"query": term}

    # Desktop Automation - Hotkeys & Window Navigation
    hotkey_keywords = {
        'new tab': 'new tab',
        'open a new tab': 'new tab',
        'close tab': 'close tab',
        'close this tab': 'close tab',
        'switch tab': 'switch tab',
        'next tab': 'switch tab',
        'previous tab': 'previous tab',
        'scroll down': 'scroll down',
        'page down': 'scroll down',
        'scroll up': 'scroll up',
        'page up': 'scroll up',
        'press enter': 'enter',
        'hit enter': 'enter',
        'select all': 'select all',
        'copy this': 'copy',
        'copy text': 'copy',
        'paste this': 'paste',
        'paste text': 'paste',
        'save this': 'save',
        'save file': 'save',
        'refresh page': 'refresh',
        'reload page': 'refresh',
        'maximize window': 'maximize',
        'minimize window': 'minimize'
    }
    for hk_phrase, hk_action in hotkey_keywords.items():
        if hk_phrase in q:
            return IntentType.DESKTOP_HOTKEY, {"action": hk_action}

    # Desktop Automation - Direct Typing at Cursor
    type_match = re.search(r"^(?:type|write at cursor|type this|write)\s+(.+)", query, re.IGNORECASE)
    if type_match and not any(w in q for w in ["note", "file", "folder", "email"]):
        extracted = type_match.group(1).strip()
        return IntentType.DESKTOP_TYPE, {"text": extracted}

    # File CRUD Operations
    # 1. Create File / Folder
    create_folder_match = re.search(r"(?:create folder|make folder|new folder)\s+([a-zA-Z0-9_\-\.\s/\\]+)", query, re.IGNORECASE)
    if create_folder_match:
        return IntentType.FILE_CREATE, {"type": "folder", "path": create_folder_match.group(1).strip()}

    create_file_match = re.search(r"(?:create file|make file|new file)\s+([a-zA-Z0-9_\-\.\s/\\]+?)(?:\s+with content\s+(.*)|\s+with\s+(.*))?$", query, re.IGNORECASE)
    if create_file_match:
        fpath = create_file_match.group(1).strip()
        fcontent = (create_file_match.group(2) or create_file_match.group(3) or "").strip()
        return IntentType.FILE_CREATE, {"type": "file", "path": fpath, "content": fcontent}

    # 2. Read File
    read_file_match = re.search(r"(?:read file|show file|open file|view file|what is in file)\s+([a-zA-Z0-9_\-\.\s/\\]+)", query, re.IGNORECASE)
    if (
        read_file_match
        and not q.startswith("open file ")
        and not any(w in q for w in ["note", "camera", "app"])
    ):
        return IntentType.FILE_READ, {"path": read_file_match.group(1).strip()}

    # 3. Update / Append File
    append_file_match = re.search(r"(?:append to file|write to file|add to file)\s+([a-zA-Z0-9_\-\.\s/\\]+?)\s+(?:content\s+|text\s+)?(.*)", query, re.IGNORECASE)
    if append_file_match:
        fpath = append_file_match.group(1).strip()
        fcontent = append_file_match.group(2).strip()
        return IntentType.FILE_UPDATE, {"path": fpath, "content": fcontent}

    # 4. Delete File / Folder
    del_folder_match = re.search(r"(?:delete folder|remove folder)\s+([a-zA-Z0-9_\-\.\s/\\]+)", query, re.IGNORECASE)
    if del_folder_match:
        return IntentType.FILE_DELETE, {"type": "folder", "path": del_folder_match.group(1).strip()}

    del_file_match = re.search(r"(?:delete file|remove file)\s+([a-zA-Z0-9_\-\.\s/\\]+)", query, re.IGNORECASE)
    if del_file_match and not any(w in q for w in ["memory", "note"]):
        return IntentType.FILE_DELETE, {"type": "file", "path": del_file_match.group(1).strip()}

    # 5. List Files
    list_files_match = re.search(r"(?:list files|show files|explore folder|show directory)(?:\s+in\s+|\s+on\s+)?(.*)?", query, re.IGNORECASE)
    if list_files_match and ('list' in q or 'show files' in q):
        target_f = (list_files_match.group(1) or "").strip()
        return IntentType.FILE_LIST, {"path": target_f}

    # -------------------------------------------------------------------------
    # Creative Capabilities & System Reliability Routing
    # -------------------------------------------------------------------------
    # 1. System Reliability Diagnostics & Audit Report
    if any(p in q for p in [
        'run system reliability diagnostics', 'reliability diagnostics',
        'run reliability check', 'system reliability check', 'check system reliability',
        'reliability health check', 'diagnose reliability subsystems', 'diagnose reliability',
        'test reliability system'
    ]):
        return IntentType.SYSTEM_RELIABILITY_DIAGNOSTICS, {}

    if any(p in q for p in [
        'generate audit report', 'create audit report', 'system audit report',
        'machine readable audit report', 'generate audit summary'
    ]):
        return IntentType.SYSTEM_AUDIT_REPORT, {}

    # 2. Creative Capabilities: Music Generation & Lyrics
    music_match = re.search(r"\b(?:compose|generate|synthesize|create)\s+(?:a\s+)?(?:song|music|lyrics|melody|instrumental|track)\b(?:\s+(?:about|on|for)\s+(.+))?", query, re.IGNORECASE)
    if music_match and not any(w in q for w in ['play', 'youtube', 'listen', 'pause', 'resume', 'skip', 'stop', 'playa']):
        topic = music_match.group(1).strip() if music_match.group(1) else "A journey through artificial intelligence"
        is_lyrics = "lyrics" in q and not any(w in q for w in ["audio", "wav", "instrumental"])
        return IntentType.CREATIVE_MUSIC_GEN, {"topic": topic, "mode": "lyrics" if is_lyrics else "full_composition"}

    # 3. Creative Capabilities: Video Assembly from Images
    video_match = re.search(r"\b(?:assemble|create|build|generate|make)\s+(?:a\s+)?video\b(?:\s+(?:from|with)\s+(.+))?", query, re.IGNORECASE)
    if video_match and any(w in q for w in ['images', 'slides', 'photos', 'clips', 'frames']):
        source = video_match.group(1).strip() if video_match.group(1) else ""
        return IntentType.CREATIVE_VIDEO_ASSEMBLE, {"source": source}

    # 4. Creative Capabilities: Image Generation & Editing
    img_edit_match = re.search(r"\b(?:edit|resize|crop|watermark|enhance)\s+image\s+([^\s]+)", query, re.IGNORECASE)
    if img_edit_match:
        target_path = img_edit_match.group(1).strip()
        op = "resize" if "resize" in q else ("crop" if "crop" in q else ("watermark" if "watermark" in q else "enhance"))
        return IntentType.CREATIVE_IMAGE_EDIT, {"image_path": target_path, "operation": op}

    img_gen_match = re.search(
        r"\b(?:generate|create|make|design|draw|paint|render)\s+(?:an?\s+)?(?:image|picture|poster|banner|flyer|artwork|illustration|graphic|photo)\b(?:\s+(?:of|showing|depicting|for|with))?\s*(.+)",
        query,
        re.IGNORECASE
    ) or re.search(r"\b(?:poster|image|picture)\s+of\s+(.+)", query, re.IGNORECASE)

    if img_gen_match and not any(w in q for w in ['video', 'note', 'document', 'report', 'presentation', 'slide', 'song', 'music', 'analysis']):
        raw_p = img_gen_match.group(1).strip()
        cleaned_p = re.sub(r"^(?:of|showing|depicting|for|with)\s+", "", raw_p, flags=re.IGNORECASE).strip()
        is_poster = any(w in q for w in ['poster', 'banner', 'flyer'])
        art_type = "poster" if is_poster else "image"
        return IntentType.CREATIVE_IMAGE_GEN, {"prompt": cleaned_p or raw_p, "artifact_type": art_type, "type": art_type}

    # 5. Creative Capabilities: Presentation (.html / slide deck)
    pres_match = re.search(r"\b(?:create|generate|make|build)\s+(?:a\s+)?(?:presentation|slide\s*deck|slides)\b(?:\s+(?:on|about|for)\s+(.+))?", query, re.IGNORECASE)
    if pres_match:
        topic = pres_match.group(1).strip() if pres_match.group(1) else "Neura AI Overview"
        return IntentType.CREATIVE_PRESENTATION_GEN, {"topic": topic}

    # 6. Creative Capabilities: Document / Report (.docx)
    doc_match = re.search(r"\b(?:create|generate|write|make)\s+(?:a\s+)?(?:document|docx|word\s+doc(?:ument)?|formal\s+report)\b(?:\s+(?:on|about|for)\s+(.+))?", query, re.IGNORECASE)
    if doc_match and not any(w in q for w in ['note', 'presentation', 'slide', 'video', 'song', 'music', 'image', 'picture']):
        topic = doc_match.group(1).strip() if doc_match.group(1) else "General Report"
        return IntentType.CREATIVE_DOCUMENT_GEN, {"topic": topic}

    # 7. Website & Web Application Analysis, Feature Breakdown, and Security Intelligence Q&A
    # "analyze this website", "analyze the website xxxxx and tell me the full details",
    # "what the security issues you get", "what security issues did you find", "is this website secure",
    # "tell me the features, usage, purpose and how it works", "how does this website work", "what is the purpose"
    is_web_security_q = (
        re.search(r"\b(?:what\s+(?:are\s+)?(?:the\s+)?security\s+(?:issues|flaws|risks|vulnerabilities|problems)\s+(?:you\s+)?(?:get|got|found|detected))\b", q)
        or re.search(r"\b(?:what\s+security\s+(?:issues|flaws|risks|vulnerabilities|problems))\b", q)
        or re.search(r"\b(?:check|inspect|verify|audit|examine|tell\s+me|show\s+me|what\s+are|what\s+about)\s+(?:the\s+)?security\s+(?:issues|flaws|status|checkup|report|vulnerabilities|score|problems)\b", q)
        or re.search(r"\b(?:is\s+(?:this|that|the)\s+website\s+secure)\b", q)
        or re.search(r"\bsecurity\s+(?:issues|flaws|vulnerabilities|checkup|status|risks)\s+(?:of|on|in|for)\s+(?:this|the|that|these)?\s*(?:website|site|webpage|page|portal)?\b", q)
        or ("security issues" in q and any(w in q for w in ["website", "site", "page", "screen", "get", "got", "found", "you", "tell", "show", "check", "inspect"]))
        or ("security" in q and any(w in q for w in ["issues", "flaws", "vulnerabilities", "checkup"]) and any(w in q for w in ["screen", "this website", "currently", "opened", "on my screen"]))
    )

    is_web_feature_q = (
        any(p in q for p in [
            "usage, purpose and how it works",
            "purpose, usage and how it works",
            "features, usage, purpose",
            "usage, purpose and how it work",
            "how does this website work",
            "how does the website work",
            "how do i use this website",
            "how to use this website",
            "what is the purpose of this website",
            "purpose of this website",
            "what does this website do",
            "explain the features and how they work",
            "features and how they work",
            "usage and purpose of this website"
        ])
        or (any(w in q for w in ["usage", "purpose", "how it works"]) and any(w in q for w in ["website", "features", "site", "webpage"]))
    )

    is_web_analysis = (
        is_web_security_q
        or is_web_feature_q
        or re.search(r"\b(?:analy[sz]e|inspect|audit|check|examine|review|investigate)\s+(?:me\s+)?(?:the\s+|this\s+|that\s+)?(?:full\s+)?(?:website|webpage|web\s+site|site|web\s+app|portal)\b", q)
        or re.search(r"\b(?:website|webpage|site)\s+(?:analy[sz]is|audit|inspection|checkup|features|details|codes|processes)\b", q)
        or (("website" in q or "site" in q or "webpage" in q) and any(w in q for w in ["features", "checkup", "full details", "processes", "inspect", "analy", "audit", "security", "usage", "purpose"]))
        or (any(u in q for u in ["http://", "https://", "www."]) and any(w in q for w in ["analy", "inspect", "audit", "details", "features", "checkup", "security"]))
        or ("checkup codes" in q and ("website" in q or "site" in q or "page" in q))
        or re.search(r"\b(?:this|that|these)\s+website\s+(?:and\s+)?(?:tell\s+me|show\s+me|give\s+me|check)\b", q)
    )
    if is_web_analysis and not any(w in q for w in ['play song', 'play music', 'play video', 'search on wikipedia for', 'look up on wikipedia']):
        # Normalize spoken domain syntax: e.g. "qshare dot io" -> "qshare.io", "qshareio dot vercel dot app" -> "qshareio.vercel.app"
        norm_q = query
        while re.search(r'([a-zA-Z0-9\-]+)\s+dot\s+([a-zA-Z0-9\-]+)', norm_q, re.IGNORECASE):
            norm_q = re.sub(r'([a-zA-Z0-9\-]+)\s+dot\s+([a-zA-Z0-9\-]+)', r'\1.\2', norm_q, flags=re.IGNORECASE)
        # Normalize spoken domain names without dot before popular TLDs (e.g. "qcr io" -> "qcr.io")
        norm_q = re.sub(r'\b([a-zA-Z0-9\-]{2,})\s+(com|org|net|io|ai|dev|app|co|in|xyz|tech|store|online|site)\b', r'\1.\2', norm_q, flags=re.IGNORECASE)

        url_match = re.search(r"https?://[^\s,'\"<>]+", norm_q, re.IGNORECASE)
        www_match = re.search(r"\bwww\.[a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,}(?::\d+)?(?:/[^\s,'\"<>]*)?", norm_q, re.IGNORECASE)
        domain_match = re.search(r"\b((?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}(?::\d+)?(?:/[^\s,'\"<>]*)?)\b", norm_q, re.IGNORECASE)
        
        target_val = None
        if url_match:
            target_val = url_match.group(0).rstrip(".,;:!?'\")")
        elif www_match:
            target_val = www_match.group(0).rstrip(".,;:!?'\")")
        elif domain_match and not domain_match.group(0).lower().endswith((".py", ".json", ".js", ".ts", ".html", ".css", ".md", ".txt", ".exe", ".log")):
            target_val = domain_match.group(0).rstrip(".,;:!?'\")")

        is_qa_mode = False
        q_type = None
        if is_web_security_q:
            is_qa_mode = True
            q_type = "security_issues"
        elif is_web_feature_q:
            is_qa_mode = True
            q_type = "features_deep_dive"
        elif any(p in q for p in ["tell me the features", "what are the features", "features of this website", "what features did you find"]):
            is_qa_mode = True
            q_type = "features_deep_dive"

        is_screen_query = any(k in q for k in [
            "on my screen", "on screen", "in my screen", "in screen",
            "currently on", "current website", "active website",
            "this website", "this site", "the website", "these website",
            "opened", "currently opened", "open website", "page on screen"
        ])

        return IntentType.WEBSITE_ANALYSIS, {
            "target": target_val or "this website",
            "query": query.strip(),
            "is_qa": is_qa_mode,
            "question_type": q_type,
            "from_screen": is_screen_query
        }

    # 8. Live Stock Market Analysis & Financial Intelligence
    # "provide the live stock report of Apple", "tell me the live stock of reliance",
    # "analyze the live stock of TCS", "analyze the live stock", "live stock report",
    # "tell me the live stock", "how is the stock of Tesla doing", "check stock price of Google"
    is_stock_query = (
        re.search(r"\b(?:provide|give|show|tell\s+me|get)\s+(?:the\s+)?(?:li+ve\s+)?stock\s+(?:report|analysis|price|quote|update)?\b", q)
        or re.search(r"\b(?:analy[sz]e|check|inspect|examine)\s+(?:the\s+)?(?:li+ve\s+)?stock\b", q)
        or re.search(r"\b(?:li+ve\s+stock\s+report|li+ve\s+stock\s+analysis|li+ve\s+stock|li+ve\s+stocks)\b", q)
        or re.search(r"\b(?:stock\s+price|stock\s+report|stock\s+market\s+analysis|stock\s+analysis)\b", q)
        or re.search(r"\b(?:how\s+is\s+the\s+stock\s+of|how\s+is\s+stock\s+of|share\s+price\s+of)\b", q)
        or ("stock" in q and any(w in q for w in ["live", "livve", "market", "report", "price", "analyze", "analyse", "quote", "share"]))
    )
    if is_stock_query and not any(w in q for w in ['chicken stock', 'vegetable stock', 'beef stock', 'in stock', 'out of stock', 'stock image', 'stock photo', 'stock video']):
        # Extract company name if specified
        company_val = None
        stop_words = {
            "", "the", "a", "an", "this", "that", "live", "livve", "my", "our",
            "current", "all", "market", "stock", "stocks", "live stock", "company",
            "top 2", "top 2 companies", "top companies"
        }

        # Pattern 1: "... of <company> [today|live|now|please]"
        m_of = re.search(r"\b(?:stock\s+(?:report|analysis|price|quote|update)?\s+(?:of|for)|stock\s+of|stock\s+for|price\s+of|shares?\s+of)\s+([a-zA-Z0-9\.\-\s]+?)(?:\s+(?:today|live|livve|now|please|market|shares?|stock))?$", query, re.IGNORECASE)
        if m_of:
            cand = m_of.group(1).strip()
            cand_clean = re.sub(r"^(?:the\s+|a\s+|an\s+)", "", cand, flags=re.IGNORECASE).strip()
            if cand_clean.lower() not in stop_words:
                company_val = cand_clean

        # Pattern 2: "analyze <company> stock"
        if not company_val:
            m_comp_stock = re.search(r"\b(?:analy[sz]e|check|inspect)\s+([a-zA-Z0-9\.\-\s]+?)\s+(?:li+ve\s+)?stocks?\b", query, re.IGNORECASE)
            if m_comp_stock:
                cand = m_comp_stock.group(1).strip()
                cand_clean = re.sub(r"^(?:the\s+|a\s+|an\s+)", "", cand, flags=re.IGNORECASE).strip()
                if cand_clean.lower() not in stop_words:
                    company_val = cand_clean

        # Pattern 3: direct company name if known ticker or company alias
        if not company_val:
            known_tickers = ["apple", "aapl", "microsoft", "msft", "google", "googl", "alphabet", "nvidia", "nvda", "tesla", "tsla", "amazon", "amzn", "meta", "netflix", "reliance", "ril", "tcs", "hdfc", "infosys", "infy", "tata motors", "icici", "sbi", "airtel", "itc"]
            for kt in known_tickers:
                if re.search(rf"\b{kt}\b", q):
                    company_val = kt
                    break

        return IntentType.STOCK_MARKET_ANALYSIS, {
            "company": company_val,
            "query": query.strip()
        }


    # System Audibility & Microphone/Speaker Hardware Check
    # "can you hear me", "am i audible", "are you able to hear me", "can you hear my voice", "check microphone", etc.
    audibility_match = (
        re.search(r"\b(?:can\s+you|are\s+you\s+able\s+to|do\s+you|able\s+to)\s+(?:hear\s+me|hear\s+my\s+voice|hear\s+us|listen\s+to\s+me|listen\s+me|hear\s+properly|hear)\b", q)
        or re.search(r"\b(?:am\s+i|i\s+am)\s+(?:audible|audible\s+to\s+you|clear\s+and\s+audible|speaking\s+audibly)\b", q)
        or re.search(r"\b(?:can\s+you\s+hear|do\s+you\s+hear|hear\s+properly)\b", q)
        or re.search(r"\b(?:check|test|verify|inspect)\s+(?:if\s+you\s+(?:can\s+)?hear\s+me|my\s+mic|my\s+microphone|microphone\s+and\s+speaker|mic\s+and\s+speaker|microphone|speaker|audio\s+devices)\b", q)
        or re.search(r"\b(?:is\s+my\s+mic|is\s+my\s+microphone|are\s+my\s+speakers?)\s+(?:working|functioning|ok|okay|connected|on)\b", q)
        or ("hear me" in q or "audible" in q)
        or (("microphone" in q or "mic" in q) and ("speaker" in q or "working" in q or "check" in q or "test" in q))
        or q in [
            'can you hear me', 'can u hear me', 'can you hear me now', 'can you hear me or not',
            'can you hear me clearly', 'am i audible', 'am i audible to you', 'am i audible or not',
            'am i audible now', 'are you able to hear me', 'can you hear my voice', 'can you listen to me',
            'are you hearing me', 'can you hear', 'can you hear properly', 'can you hear properly or not',
            'check microphone', 'check my mic', 'test microphone',
            'check speaker', 'check my speaker', 'check microphone and speaker', 'check mic and speaker'
        ]
        or any(p in q for p in [
            'can you hear me', 'am i audible', 'are you able to hear me', 'can you hear my voice',
            'can you listen to me', 'check my microphone', 'test my microphone', 'is my microphone working',
            'check microphone and speaker', 'check mic and speaker', 'can you hear properly'
        ])
    )
    if audibility_match:
        return IntentType.SYSTEM_AUDIBILITY_CHECK, {}

    # System controls - Volume
    if any(v in q for v in ['volume up', 'increase volume', 'louder']):
        return IntentType.SYSTEM_VOLUME, {"action": "up"}
    if any(v in q for v in ['volume down', 'decrease volume', 'lower volume', 'softer']):
        return IntentType.SYSTEM_VOLUME, {"action": "down"}
    if any(v in q for v in ['mute volume', 'mute', 'unmute']):
        return IntentType.SYSTEM_VOLUME, {"action": "toggle_mute"}
    if 'volume' in q:
        numbers = re.findall(r'\d+', q)
        if numbers:
            return IntentType.SYSTEM_VOLUME, {"action": "set", "level": int(numbers[0])}
        return IntentType.SYSTEM_VOLUME, {"action": "ask_level"}

    # System controls - Brightness
    if any(b in q for b in ['brightness up', 'increase brightness', 'brighter']):
        return IntentType.SYSTEM_BRIGHTNESS, {"action": "up"}
    if any(b in q for b in ['brightness down', 'decrease brightness', 'dimmer']):
        return IntentType.SYSTEM_BRIGHTNESS, {"action": "down"}
    if 'brightness' in q:
        numbers = re.findall(r'\d+', q)
        if numbers:
            return IntentType.SYSTEM_BRIGHTNESS, {"action": "set", "level": int(numbers[0])}
        return IntentType.SYSTEM_BRIGHTNESS, {"action": "ask_level"}

    # Vision / Face Recognition
    if any(phrase in q for phrase in [
        'recognize face', 'recognize my face', 'face recognition', 'scan my face',
        'scan face', 'verify face', 'verify my identity', 'verify identity',
        'who is in front of the camera', 'who is at the camera', 'who is in camera',
        'look at me', 'who am i', 'identify me', 'identify face'
    ]):
        return IntentType.VISION_FACE_RECOGNIZE, {}

    # Camera
    if any(c in q for c in ['camera', 'open camera', 'webcam', 'take photo']):
        return IntentType.SYSTEM_CAMERA, {}

    folder_open_match = re.match(
        r"^(?:please\s+)?open\s+(?:this\s+)?(.+?)\s+folder\s+"
        r"(?:from|in|on)\s+(?:my\s+)?(desktop|downloads|documents|music|pictures)$",
        q,
        re.IGNORECASE,
    )
    if folder_open_match:
        return IntentType.SYSTEM_FOLDER_OPEN, {
            "folder": folder_open_match.group(1).strip(),
            "location": folder_open_match.group(2).strip(),
        }

    file_open_match = re.match(
        r"^(?:please\s+)?open\s+(?:this\s+)?(?:file\s+)?(.+?)"
        r"(?:\s+(?:from|in|on)\s+(?:my\s+)?"
        r"(desktop|downloads|documents|music|pictures))?$",
        q,
        re.IGNORECASE,
    )
    if file_open_match:
        target = file_open_match.group(1).strip()
        location = file_open_match.group(2)
        known_file_extension = bool(re.search(
            r"\.(?:pdf|docx?|xlsx?|pptx?|txt|csv|rtf|odt|ods|zip|rar|png|jpe?g|gif)$",
            target,
            re.IGNORECASE,
        ))
        known_file_description = bool(re.search(
            r"\b(?:pdf|word|excel|spreadsheet|powerpoint|text|csv|image|"
            r"document|file|sheet)\s*(?:file|document|sheet|file)?\b",
            target,
            re.IGNORECASE,
        ))
        if location or known_file_extension or known_file_description or q.startswith("open file "):
            return IntentType.SYSTEM_FILE_OPEN, {
                "file": target,
                "location": location,
            }

    # Compound YouTube Search command: "open youtube and search for...", "search ... on youtube", etc.
    youtube_search_patterns = [
        r"^(?:please\s+)?open\s+(?:up\s+)?youtube(?:\s+(?:and|then)\s+)?(?:search\s+(?:for\s+)?|find\s+)(.+)$",
        r"^(?:please\s+)?(?:search\s+(?:for\s+)?|find\s+)(.+?)\s+(?:on\s+youtube|in\s+youtube)$",
        r"^(?:please\s+)?(?:search\s+(?:on\s+|in\s+)?youtube\s+(?:for\s+)?)(.+)$",
    ]
    for pattern in youtube_search_patterns:
        yt_search_match = re.match(pattern, q, re.IGNORECASE)
        if yt_search_match:
            search_target = yt_search_match.group(1).strip()
            search_target = re.sub(r"^for\s+", "", search_target, flags=re.IGNORECASE).strip()
            if search_target:
                return IntentType.SYSTEM_YOUTUBE_SEARCH, {"query": search_target}

    # Compound YouTube Screen Play / Click / Open command:
    # e.g. "open youtube and play the first song", "open you tube and click on the second song", "open youtube and play any mix"
    compound_yt_match = re.match(
        r"^(?:please\s+)?open\s+(?:up\s+)?(?:youtube|you\s+tube)\s+(?:and\s+|then\s+)?"
        r"(?:play\s+|click\s+(?:on\s+)?|select\s+|open\s+)(?:the\s+|a\s+|an\s+|any\s+)?(.+)$",
        q,
        re.IGNORECASE,
    )
    if compound_yt_match:
        sub_target = compound_yt_match.group(1).strip()
        # Check if sub_target refers to an on-screen element (ordinal, mix, song, video, link, result, etc.)
        is_screen_target = any(
            re.search(rf"\b{w}\b", sub_target.lower())
            for w in [
                "first", "1st", "second", "2nd", "third", "3rd", "fourth", "4th", "fifth", "5th",
                "sixth", "6th", "seventh", "7th", "eighth", "8th", "ninth", "9th", "tenth", "10th",
                "top", "one", "two", "three", "four", "song", "video", "track", "mix", "mixes",
                "link", "result", "tab", "chip"
            ]
        ) or bool(re.search(r"^\d+", sub_target))
        if is_screen_target:
            return IntentType.SCREEN_PLAY, {"target": sub_target, "open_youtube": True}
        else:
            return IntentType.SYSTEM_YOUTUBE_PLAY, {"song": sub_target}

    # Compound YouTube Play command: opening the site is part of the play request
    youtube_play_match = re.match(
        r"^(?:please\s+)?open\s+(?:up\s+)?(?:youtube|you\s+tube)(?:\s+(?:and|then)\s+)?"
        r"(?:play\s+(?:a\s+|the\s+)?|playa\s+)(.+)$",
        q,
        re.IGNORECASE,
    )
    if youtube_play_match:
        song = youtube_play_match.group(1).strip()
        if song:
            return IntentType.SYSTEM_YOUTUBE_PLAY, {"song": song}

    play_on_yt_match = re.match(
        r"^(?:please\s+)?play\s+(.+?)\s+(?:on\s+youtube|in\s+youtube)$",
        q,
        re.IGNORECASE,
    )
    if play_on_yt_match:
        song = play_on_yt_match.group(1).strip()
        if song:
            return IntentType.SYSTEM_YOUTUBE_PLAY, {"song": song}

    # Application management
    if 'close outlook' in q or 'close mail' in q:
        return IntentType.SYSTEM_APP_CLOSE, {"app_name": "outlook"}
    if q.startswith('close ') or ' close ' in q:
        app_target = q.split('close', 1)[1].strip()
        return IntentType.SYSTEM_APP_CLOSE, {"app_name": app_target}

    if q.startswith('open ') or q.startswith('launch '):
        app_target = q.replace('launch', '').replace('open', '').strip()
        # Ensure it's not "open camera" (already handled above)
        if app_target != "camera":
            return IntentType.SYSTEM_APP_OPEN, {"app_name": app_target}

    # A requested song is a YouTube playback request, not a conversation.
    song_play_match = re.match(
        r"^(?:please\s+)?(?:play\s+(?:a\s+|an\s+|the\s+)?|playa\s+)(.+)$",
        q,
        re.IGNORECASE,
    )
    if song_play_match:
        song = song_play_match.group(1).strip()
        if song and song not in {"song", "music"} and any(
            word in song for word in ["song", "music", "track"]
        ):
            return IntentType.SYSTEM_YOUTUBE_PLAY, {"song": song}

    # Notes
    if any(n in q for n in ['take a note', 'write a note', 'make a note', 'save a note']):
        return IntentType.SYSTEM_NOTES, {"action": "write"}
    if any(n in q for n in ['read note', 'show note', 'check note', 'read notes']):
        return IntentType.SYSTEM_NOTES, {"action": "read"}

    # Alarms, Alerts, and Reminders
    if any(k in q for k in ['alarm', 'alert', 'remind', 'reminder', 'timer']):
        from brain.alert_service import parse_alert_request
        alert_data = parse_alert_request(query)
        action = alert_data.get("action")
        if action == "list":
            return IntentType.SYSTEM_ALERT_LIST, alert_data
        elif action == "cancel":
            return IntentType.SYSTEM_ALERT_CANCEL, alert_data
        elif action == "stop":
            return IntentType.SYSTEM_ALERT_STOP, alert_data
        elif action == "set" and alert_data.get("success"):
            return IntentType.SYSTEM_ALERT_SET, alert_data
        elif any(r in q for r in [
            'set a reminder', 'set reminder', 'remind me', 'add reminder', 'set alert',
            'set an alert', 'set alarm', 'set an alarm', 'give me alert', 'give me an alert',
            'wake me up', 'notify me in', 'alert me in', 'alert me after', 'remind me after',
            'remind me in', 'set timer', 'start timer'
        ]):
            return IntentType.SYSTEM_ALERT_SET, alert_data

    # Cross-App & System Desktop Notifications
    if any(k in q for k in ['notification', 'notifications']):
        if any(c in q for c in ['clear', 'delete', 'remove', 'dismiss', 'reset']):
            return IntentType.SYSTEM_NOTIFICATION_CLEAR, {"query": query}
        else:
            app_filter = None
            for app_cand in ['whatsapp', 'chrome', 'edge', 'outlook', 'email', 'system', 'slack', 'telegram', 'discord', 'browser']:
                if app_cand in q:
                    app_filter = app_cand
                    break
            return IntentType.SYSTEM_NOTIFICATION_QUERY, {"query": query, "app_filter": app_filter}

    # Media controls
    if any(m in q for m in ['pause song', 'pause video', 'pause music', 'resume music', 'pause or resume', 'pause media']):
        return IntentType.SYSTEM_MEDIA, {"action": "play_pause"}
    if any(m in q for m in ['next song', 'next track', 'skip song', 'next media']):
        return IntentType.SYSTEM_MEDIA, {"action": "next"}
    if any(m in q for m in ['previous song', 'last song', 'previous track', 'previous media']):
        return IntentType.SYSTEM_MEDIA, {"action": "previous"}
    if any(m in q for m in ['what song is playing', 'media status', 'check media']):
        return IntentType.SYSTEM_MEDIA, {"action": "status"}

    # Jokes
    if 'joke' in q or 'jokes' in q:
        return IntentType.SYSTEM_JOKE, {}

    # Lookups - Wikipedia
    if 'wikipedia' in q:
        target = q.replace('wikipedia', '').strip()
        return IntentType.LOOKUP_WIKIPEDIA, {"query": target}
    if q.startswith('who is ') or q.startswith('what is ') or q.startswith('about '):
        # Could be quick wikipedia lookup if short query, or conversational
        words = q.split()
        if len(words) <= 5:
            # Let wikipedia or conversation handle
            target = q.replace('who is', '').replace('what is', '').replace('about', '').strip()
            return IntentType.LOOKUP_WIKIPEDIA, {"query": target}

    # Lookups - Search
    if q.startswith('search ') or q.startswith('find ') or 'google ' in q:
        search_target = q.replace('search for', '').replace('search', '').replace('find', '').replace('google', '').strip()
        return IntentType.LOOKUP_SEARCH, {"query": search_target}

    # Lookups - Weather
    if 'weather' in q:
        return IntentType.LOOKUP_WEATHER, {}

    # Default to LLM Brain / Conversation
    return IntentType.CONVERSATION, {}
