"""
FINDORA AI - Memory Operations Service
Orchestrates AI processing + database operations.
"""

import logging
from typing import Dict, Any, List, Optional

from services.ai_service import process_input
from database.db_manager import (
    save_memory, find_memory, update_memory, delete_memory,
    get_all_memories, upsert_memory, search_memories_fuzzy, get_memory_by_id
)

logger = logging.getLogger(__name__)

PROFILE_ID = "demo"  # Single-profile prototype


def handle_user_input(raw_text: str) -> Dict[str, Any]:
    """
    Main entry point for all user interactions.
    Processes text, determines intent, interacts with DB, returns structured result.

    Returns dict with:
        status: "success" | "not_found" | "clarify" | "error" | "unknown"
        intent: detected intent string
        message: human-readable response
        data: relevant memory records (list)
        extracted: AI extraction result dict
    """
    if not raw_text or not raw_text.strip():
        return {
            "status": "error",
            "intent": "UNKNOWN",
            "message": "Please say or type something first.",
            "data": [],
            "extracted": {}
        }

    extracted = process_input(raw_text)
    intent = extracted.get("intent", "UNKNOWN")
    item_name = extracted.get("item_name", "").strip()
    location = extracted.get("location") or ""
    language = extracted.get("language", "en")
    engine = extracted.get("engine", "rules")
    confidence = extracted.get("confidence", 0.0)

    logger.info(f"Intent={intent}, Item='{item_name}', Location='{location}', Engine={engine}, Conf={confidence:.2f}")

    # ── REMEMBER ──────────────────────────────────────────────────────────────
    if intent == "REMEMBER":
        if not item_name:
            return _result("error", intent, "I couldn't identify the item name. Please try again.", [], extracted)
        if not location:
            return _result("error", intent, f"I understood you're saving '{item_name}', but couldn't identify the location. Please include where it is.", [], extracted)

        result = upsert_memory(PROFILE_ID, item_name, location, language, raw_text)
        action = result["action"]
        mem = get_memory_by_id(result["memory_id"])
        records = [mem] if mem else []

        if action == "created":
            msg = f"✅ Got it! I've saved your **{item_name}** location: *{location}*."
        else:
            msg = f"🔄 Updated! Your **{item_name}** is now at: *{location}*."

        return _result("success", intent, msg, records, extracted)

    # ── FIND ──────────────────────────────────────────────────────────────────
    elif intent == "FIND":
        if not item_name:
            return _result("error", intent, "I couldn't identify what you're looking for. Please try again.", [], extracted)

        matches = find_memory(PROFILE_ID, item_name)

        if not matches:
            # Try broad search
            matches = search_memories_fuzzy(PROFILE_ID, item_name)

        if not matches:
            msg = (f"❓ I couldn't find **{item_name}** in your memories. "
                   f"Would you like to tell me where you kept it?")
            return _result("not_found", intent, msg, [], extracted)

        if len(matches) == 1:
            m = matches[0]
            msg = f"📍 Your **{m['item_name']}** is at: **{m['location']}**."
            return _result("success", intent, msg, matches, extracted)

        # Multiple matches – ask for clarification
        names = ", ".join(f"**{m['item_name']}**" for m in matches[:5])
        msg = f"🔍 I found {len(matches)} items matching '{item_name}': {names}. Which one did you mean?"
        return _result("clarify", intent, msg, matches, extracted)

    # ── UPDATE ────────────────────────────────────────────────────────────────
    elif intent == "UPDATE":
        if not item_name:
            return _result("error", intent, "I couldn't identify the item to update. Please try again.", [], extracted)
        if not location:
            return _result("error", intent, f"I understood you're updating '{item_name}', but couldn't identify the new location.", [], extracted)

        existing = find_memory(PROFILE_ID, item_name)
        exact = [m for m in existing if m["item_name"].lower() == item_name.lower()]

        if not exact:
            # Save as new
            mid = save_memory(PROFILE_ID, item_name, location, language, raw_text)
            mem = get_memory_by_id(mid)
            msg = f"✅ No existing record found. I've saved **{item_name}** at: *{location}*."
            return _result("success", intent, msg, [mem] if mem else [], extracted)

        mem = exact[0]
        update_memory(mem["memory_id"], location)
        updated = get_memory_by_id(mem["memory_id"])
        msg = f"🔄 Updated! Your **{item_name}** is now at: **{location}**."
        return _result("success", intent, msg, [updated] if updated else [], extracted)

    # ── DELETE ────────────────────────────────────────────────────────────────
    elif intent == "DELETE":
        if not item_name:
            return _result("error", intent, "I couldn't identify which memory to delete.", [], extracted)

        existing = find_memory(PROFILE_ID, item_name)
        if not existing:
            return _result("not_found", intent, f"No memory found for **{item_name}**.", [], extracted)

        if len(existing) == 1:
            delete_memory(existing[0]["memory_id"])
            msg = f"🗑️ Deleted the memory for **{item_name}**."
            return _result("success", intent, msg, [], extracted)

        # Multiple – return for UI to handle
        msg = f"I found {len(existing)} items matching '{item_name}'. Please select which one to delete."
        return _result("clarify", intent, msg, existing, extracted)

    # ── LIST ──────────────────────────────────────────────────────────────────
    elif intent == "LIST":
        memories = get_all_memories(PROFILE_ID)
        if not memories:
            msg = "You have no saved memories yet. Try saying 'I kept my keys on the table'."
        else:
            msg = f"📚 You have **{len(memories)}** saved memories."
        return _result("success", intent, msg, memories, extracted)

    # ── UNKNOWN ───────────────────────────────────────────────────────────────
    else:
        return _result("unknown", intent,
                       "I didn't understand that. Try:\n"
                       "• 'My passport is in the blue folder'\n"
                       "• 'Where is my passport?'\n"
                       "• 'I moved my keys to the hall table'",
                       [], extracted)


def _result(status: str, intent: str, message: str,
            data: List[Dict], extracted: Dict) -> Dict[str, Any]:
    return {
        "status": status,
        "intent": intent,
        "message": message,
        "data": data,
        "extracted": extracted
    }


def perform_delete(memory_id: int) -> bool:
    """Direct delete by memory_id (called from UI confirmation)."""
    return delete_memory(memory_id)


def perform_update(memory_id: int, new_location: str) -> bool:
    """Direct update by memory_id (called from UI edit form)."""
    return update_memory(memory_id, new_location)


def get_all_user_memories() -> List[Dict[str, Any]]:
    return get_all_memories(PROFILE_ID)
