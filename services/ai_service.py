"""
FINDORA AI - AI Service
Integrates Google Gemini API for intent detection and entity extraction.
Falls back to rule-based parsing when API key is unavailable.
"""

import os
import re
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# ─── Gemini Setup ─────────────────────────────────────────────────────────────

_gemini_client = None
_gemini_available = False


def _init_gemini():
    global _gemini_client, _gemini_available
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        logger.warning("GEMINI_API_KEY not set – using rule-based fallback.")
        return
    try:
        from google import genai
        _gemini_client = genai.Client(api_key=api_key)
        _gemini_available = True
        logger.info("Gemini API initialised successfully.")
    except Exception as exc:
        logger.warning(f"Gemini init failed: {exc} – using rule-based fallback.")


_init_gemini()


# ─── Prompts ──────────────────────────────────────────────────────────────────

_SYSTEM_PROMPT = """You are FINDORA AI, a multilingual household memory assistant for Indian users.
Your task is to analyse a user's input (which may be in English, Tamil, Hindi, Tanglish or Hinglish)
and extract structured intent information.

Always respond with ONLY valid JSON (no markdown, no explanation).

Required JSON format:
{
  "intent":    "REMEMBER" | "FIND" | "UPDATE" | "DELETE" | "LIST" | "UNKNOWN",
  "item_name": "<extracted item name, in English if possible>",
  "location":  "<extracted location description, or null>",
  "language":  "en" | "ta" | "hi" | "mixed",
  "confidence": 0.0 to 1.0,
  "response_text": "<friendly response in the same language as the user's input>"
}

Rules:
- REMEMBER: user is telling you where something is stored.
- FIND: user is asking for the location of something.
- UPDATE: user is saying they moved something to a new location.
- DELETE: user wants to remove a stored memory.
- LIST: user wants to see all saved memories.
- UNKNOWN: none of the above.
- Extract only what is explicitly stated. Never invent locations.
- For mixed language inputs (Tanglish, Hinglish), set language to "mixed".
- Keep item_name concise (e.g. "Passport", "House Keys", "Blood Pressure Medicine").
- Keep location descriptive but concise (e.g. "Blue folder in bedroom cupboard").
"""


# ─── Gemini Extraction ────────────────────────────────────────────────────────

def _extract_via_gemini(user_input: str) -> Optional[Dict[str, Any]]:
    if not _gemini_available or not _gemini_client:
        return None
    try:
        from google.genai import types
        prompt = f"{_SYSTEM_PROMPT}\n\nUser input: {user_input}"
        response = _gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=512,
                response_mime_type="application/json",
            ),
        )
        raw = response.text.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        result = json.loads(raw)
        return result
    except Exception as exc:
        logger.warning(f"Gemini extraction failed: {exc}")
        return None


# ─── Rule-Based Fallback ──────────────────────────────────────────────────────

_REMEMBER_PATTERNS = [
    r"(?:i (?:kept|placed|put|stored|left)|(?:kept|placed|put|stored|left)) (?:my )?(.+?) (?:in|inside|on|at|under|near|behind|on top of) (.+)",
    r"(?:my )?(.+?) (?:is|are|irukku|irukkunnu|hai|hain|tha|thi) (?:in|inside|on|at|under|near|behind) (.+)",
    r"(?:store|save|remember) (?:that )?(?:my )?(.+?) (?:is )?(?:in|inside|on|at) (.+)",
    r"(.+?)\s+(?:blue folder|drawer|cupboard|table|shelf|bag|box|rack|wardrobe|cabinet|room|pocket|purse|wallet|handbag|almari|dost|mez|kursi)\s*[-–la irukku\s]*(.+)?",
]

_FIND_PATTERNS = [
    r"(?:where is|where are|where did i (?:keep|put|store|place)|find|search for|show me)(?: my)? (.+?)[\?]?$",
    r"(.+?) (?:enga irukku|engae irukku|kahaa hai|kahan hai|kahan rakkha|where)[?]?$",
    r"(?:locate|tell me where|can you find)(?: my)? (.+?)[\?]?$",
    r"i (?:can't|cannot) find(?: my)? (.+?)[\?]?$",
]

_UPDATE_PATTERNS = [
    r"i (?:moved|shifted|transferred|relocated|kept)(?: my)? (.+?) (?:to|into|on|at) (.+)",
    r"(?:update|change)(?: the)? location of(?: my)? (.+?) to (.+)",
    r"(.+?) (?:is now|ab|ippo) (?:in|on|at|inside|under|near) (.+)",
    r"i (?:moved|shifted)(?: my)? (.+?) (?:from .+? )?to (.+)",
]

_DELETE_PATTERNS = [
    r"(?:delete|remove|forget)(?: my)? (.+?)[\?]?$",
    r"i (?:don't|dont) (?:need|want)(?: to remember)? (.+?) anymore",
    r"(?:erase|clear)(?: the record of)?(?: my)? (.+?)[\?]?$",
]

_LIST_PATTERNS = [
    r"(?:show|list|display|see)(?: all| my)? (?:memories|items|saved items|things|stuff)",
    r"what (?:have i saved|did i save|is saved|do i have stored)",
    r"(?:all|my) memories",
    r"naan save panna items",
    r"meri saved cheezein",
]


def _detect_language(text: str) -> str:
    tamil_chars = re.search(r"[\u0B80-\u0BFF]", text)
    hindi_chars = re.search(r"[\u0900-\u097F]", text)
    tanglish = re.search(r"\b(irukku|irukken|irukka|vechuruken|poi|enna|enga|engae|naan|ippo|la\b)", text, re.I)
    hinglish = re.search(r"\b(hai|hain|mera|meri|kahaa|kahan|rakha|rakkha|ab|waha|yaha)\b", text, re.I)

    if tamil_chars:
        return "ta"
    if hindi_chars:
        return "hi"
    if tanglish and hinglish:
        return "mixed"
    if tanglish:
        return "mixed"  # Tanglish = mixed Tamil+English
    if hinglish:
        return "mixed"
    return "en"


def _clean_item(raw: str) -> str:
    raw = raw.strip().rstrip("?.,!").strip()
    for word in ["my", "the", "a", "an", "our"]:
        raw = re.sub(rf"^{word}\s+", "", raw, flags=re.I)
    return raw.title()


def _extract_via_rules(user_input: str) -> Dict[str, Any]:
    text = user_input.strip()
    lang = _detect_language(text)

    # Try REMEMBER
    for pattern in _REMEMBER_PATTERNS:
        m = re.search(pattern, text, re.I)
        if m:
            groups = m.groups()
            item = _clean_item(groups[0]) if len(groups) > 0 else ""
            location = groups[1].strip() if len(groups) > 1 and groups[1] else ""
            if item and location:
                return {
                    "intent": "REMEMBER",
                    "item_name": item,
                    "location": location,
                    "language": lang,
                    "confidence": 0.75,
                    "response_text": f"Got it! I've noted that your {item} is {location}."
                }

    # Try FIND
    for pattern in _FIND_PATTERNS:
        m = re.search(pattern, text, re.I)
        if m:
            item = _clean_item(m.group(1))
            return {
                "intent": "FIND",
                "item_name": item,
                "location": None,
                "language": lang,
                "confidence": 0.80,
                "response_text": f"Let me find your {item}..."
            }

    # Try UPDATE
    for pattern in _UPDATE_PATTERNS:
        m = re.search(pattern, text, re.I)
        if m:
            groups = m.groups()
            item = _clean_item(groups[0]) if len(groups) > 0 else ""
            location = groups[1].strip() if len(groups) > 1 and groups[1] else ""
            if item and location:
                return {
                    "intent": "UPDATE",
                    "item_name": item,
                    "location": location,
                    "language": lang,
                    "confidence": 0.75,
                    "response_text": f"Updated! Your {item} is now at {location}."
                }

    # Try DELETE
    for pattern in _DELETE_PATTERNS:
        m = re.search(pattern, text, re.I)
        if m:
            item = _clean_item(m.group(1))
            return {
                "intent": "DELETE",
                "item_name": item,
                "location": None,
                "language": lang,
                "confidence": 0.75,
                "response_text": f"I'll remove the memory for your {item}."
            }

    # Try LIST
    for pattern in _LIST_PATTERNS:
        if re.search(pattern, text, re.I):
            return {
                "intent": "LIST",
                "item_name": "",
                "location": None,
                "language": lang,
                "confidence": 0.90,
                "response_text": "Here are all your saved memories."
            }

    # Last resort: check if it's a plain item name (might be a FIND query)
    if 1 <= len(text.split()) <= 5 and "?" in text:
        item = _clean_item(text.replace("?", ""))
        return {
            "intent": "FIND",
            "item_name": item,
            "location": None,
            "language": lang,
            "confidence": 0.55,
            "response_text": f"Searching for your {item}..."
        }

    return {
        "intent": "UNKNOWN",
        "item_name": "",
        "location": None,
        "language": lang,
        "confidence": 0.0,
        "response_text": "I'm sorry, I didn't understand that. Could you try again?"
    }


# ─── Public API ───────────────────────────────────────────────────────────────

def process_input(user_input: str) -> Dict[str, Any]:
    """
    Main entry point. Tries Gemini first, falls back to rules.
    Always returns a dict with keys: intent, item_name, location, language, confidence, response_text, engine.
    """
    if not user_input or not user_input.strip():
        return {
            "intent": "UNKNOWN",
            "item_name": "",
            "location": None,
            "language": "en",
            "confidence": 0.0,
            "response_text": "Please say or type something first.",
            "engine": "none"
        }

    result = _extract_via_gemini(user_input)
    if result:
        result["engine"] = "gemini"
        result.setdefault("item_name", "")
        result.setdefault("location", None)
        result.setdefault("confidence", 0.85)
        return result

    result = _extract_via_rules(user_input)
    result["engine"] = "rules"
    return result


def is_gemini_available() -> bool:
    return _gemini_available


def get_engine_status() -> str:
    if _gemini_available:
        return "🤖 Gemini AI"
    return "📋 Rule-based (set GEMINI_API_KEY for full AI)"
