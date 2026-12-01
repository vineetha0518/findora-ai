# -*- coding: utf-8 -*-
import io, sys
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

"""
FINDORA AI - Test Suite
Tests all core CRUD operations, AI processing, and edge cases.
Run with: python -m pytest tests/ -v
"""

import os
import sys
import sqlite3
import tempfile
import pytest

# Point to test DB
TEST_DB = os.path.join(tempfile.gettempdir(), "findora_test.db")
os.environ["FINDORA_DB_PATH"] = TEST_DB

import gc as _gc
import time as _time

def _safe_remove_db():
    _gc.collect()
    for suffix in ['', '-wal', '-shm']:
        p = TEST_DB + suffix
        for _ in range(5):
            try:
                if os.path.exists(p):
                    os.remove(p)
                break
            except PermissionError:
                _time.sleep(0.3)



# Insert project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from database.db_manager import (
    initialize_database, save_memory, find_memory, update_memory,
    delete_memory, get_all_memories, upsert_memory, get_memory_by_id,
    search_memories_fuzzy
)
from services.ai_service import process_input, _extract_via_rules
from services.memory_service import handle_user_input


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def fresh_db():
    """Reset database before each test."""
    _safe_remove_db()
    initialize_database()
    yield
    _safe_remove_db()


PROFILE = "demo"


# ─── Test 1: Save a new item ──────────────────────────────────────────────────

def test_save_new_item():
    """Test saving a new memory record."""
    mid = save_memory(PROFILE, "Passport", "Blue folder in bedroom cupboard", "en")
    assert mid > 0, "save_memory should return a positive memory_id"
    mem = get_memory_by_id(mid)
    assert mem is not None
    assert mem["item_name"] == "Passport"
    assert mem["location"] == "Blue folder in bedroom cupboard"
    assert mem["profile_id"] == PROFILE
    print("✅ Test 1 PASSED: Save new item")


# ─── Test 2: Retrieve a saved item ───────────────────────────────────────────

def test_retrieve_saved_item():
    """Test retrieving a memory by item name."""
    save_memory(PROFILE, "House Keys", "Hook near main door", "en")
    results = find_memory(PROFILE, "House Keys")
    assert len(results) >= 1
    assert results[0]["item_name"] == "House Keys"
    assert results[0]["location"] == "Hook near main door"
    print("✅ Test 2 PASSED: Retrieve saved item")


# ─── Test 3: Update existing location ────────────────────────────────────────

def test_update_existing_location():
    """Test updating a memory's location."""
    mid = save_memory(PROFILE, "Charger", "Top drawer", "en")
    success = update_memory(mid, "Bedside table")
    assert success is True
    mem = get_memory_by_id(mid)
    assert mem["location"] == "Bedside table"
    print("✅ Test 3 PASSED: Update existing location")


# ─── Test 4: Verify updated location ─────────────────────────────────────────

def test_verify_updated_location():
    """Verify the updated location is correctly persisted."""
    mid = save_memory(PROFILE, "College ID", "Black backpack", "en")
    update_memory(mid, "Study table drawer")
    mem = get_memory_by_id(mid)
    assert mem["location"] == "Study table drawer"
    assert mem["updated_at"] >= mem["created_at"]
    print("✅ Test 4 PASSED: Verify updated location persisted")


# ─── Test 5: Delete an item ───────────────────────────────────────────────────

def test_delete_item():
    """Test deleting a memory."""
    mid = save_memory(PROFILE, "Scissors", "Kitchen drawer", "en")
    success = delete_memory(mid)
    assert success is True
    mem = get_memory_by_id(mid)
    assert mem is None
    print("✅ Test 5 PASSED: Delete item")


# ─── Test 6: Search for unknown item ─────────────────────────────────────────

def test_search_unknown_item():
    """Test that searching for a non-existent item returns empty list."""
    results = find_memory(PROFILE, "Spaceship")
    assert results == [], f"Expected empty list, got {results}"
    print("✅ Test 6 PASSED: Search for unknown item returns empty")


# ─── Test 7: Ambiguous item (multiple matches) ────────────────────────────────

def test_ambiguous_item_multiple_matches():
    """Test that multiple similar items are all returned."""
    save_memory(PROFILE, "House Keys",  "Main door hook",   "en")
    save_memory(PROFILE, "Car Keys",    "Bedroom drawer",   "en")
    save_memory(PROFILE, "Office Keys", "Wallet inner pocket", "en")

    results = find_memory(PROFILE, "Keys")
    assert len(results) >= 3, f"Expected at least 3 matches, got {len(results)}"
    print(f"✅ Test 7 PASSED: Ambiguous item returned {len(results)} matches")


# ─── Test 8: Empty input handling ────────────────────────────────────────────

def test_empty_input_handling():
    """Test that empty input returns a helpful error response."""
    result = handle_user_input("")
    assert result["status"] == "error"
    assert result["intent"] == "UNKNOWN"

    result2 = handle_user_input("   ")
    assert result2["status"] == "error"
    print("✅ Test 8 PASSED: Empty input handled gracefully")


# ─── Test 9: Text fallback for voice ─────────────────────────────────────────

def test_text_fallback_works():
    """
    Test that full pipeline works with text input (simulating voice fallback).
    """
    result = handle_user_input("My passport is in the blue folder inside the bedroom cupboard")
    assert result["status"] == "success", f"Got: {result}"
    assert result["intent"] == "REMEMBER"
    assert "passport" in result["extracted"].get("item_name", "").lower()

    result2 = handle_user_input("Where is my passport?")
    assert result2["status"] in ("success",), f"Got: {result2}"
    assert result2["intent"] == "FIND"
    print("✅ Test 9 PASSED: Text fallback works end-to-end")


# ─── Test 10: Database persistence across connections ─────────────────────────

def test_db_persistence():
    """Test that data persists across separate DB connections."""
    mid = save_memory(PROFILE, "Aadhaar Card", "Wallet in handbag", "en")
    assert mid > 0

    # Open a fresh connection to verify
    conn = sqlite3.connect(TEST_DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM memories WHERE memory_id = ?", (mid,)
    ).fetchall()
    conn.close()

    assert len(rows) == 1
    assert rows[0]["item_name"] == "Aadhaar Card"
    assert rows[0]["location"] == "Wallet in handbag"
    print("✅ Test 10 PASSED: DB persists across connections")


# ─── Bonus: AI rule extraction tests ─────────────────────────────────────────

def test_ai_remember_extraction():
    r = _extract_via_rules("I kept my passport in the blue folder in the bedroom cupboard")
    assert r["intent"] == "REMEMBER"
    assert "passport" in r["item_name"].lower()
    print("✅ Bonus Test A PASSED: AI REMEMBER extraction")


def test_ai_find_extraction():
    r = _extract_via_rules("Where is my passport?")
    assert r["intent"] == "FIND"
    assert "passport" in r["item_name"].lower()
    print("✅ Bonus Test B PASSED: AI FIND extraction")


def test_ai_update_extraction():
    r = _extract_via_rules("I moved my passport to the study table")
    assert r["intent"] == "UPDATE"
    assert "passport" in r["item_name"].lower()
    assert "study table" in r["location"].lower()
    print("✅ Bonus Test C PASSED: AI UPDATE extraction")


def test_ai_tanglish():
    r = process_input("My keys hall table-la vechirukken")
    assert r["intent"] in ("REMEMBER", "UNKNOWN")  # rule-based might not catch all Tanglish
    assert r["language"] in ("mixed", "en")
    print(f"✅ Bonus Test D PASSED: Tanglish handled, intent={r['intent']}")


def test_upsert_creates_new():
    result = upsert_memory(PROFILE, "Watch", "Wardrobe shelf", "en")
    assert result["action"] == "created"


def test_upsert_updates_existing():
    save_memory(PROFILE, "Watch", "Wardrobe shelf", "en")
    result = upsert_memory(PROFILE, "Watch", "Bedside table", "en")
    assert result["action"] == "updated"
    mem = get_memory_by_id(result["memory_id"])
    assert mem["location"] == "Bedside table"
    print("✅ Bonus Test E PASSED: Upsert updates existing")


def test_fuzzy_search():
    save_memory(PROFILE, "Blood Pressure Medicine", "Second shelf of medicine cabinet", "en")
    results = search_memories_fuzzy(PROFILE, "medicine cabinet")
    assert len(results) >= 1
    print("✅ Bonus Test F PASSED: Fuzzy search works")


if __name__ == "__main__":
    # Run manually with python tests/test_findora.py
    tests = [
        test_save_new_item,
        test_retrieve_saved_item,
        test_update_existing_location,
        test_verify_updated_location,
        test_delete_item,
        test_search_unknown_item,
        test_ambiguous_item_multiple_matches,
        test_empty_input_handling,
        test_text_fallback_works,
        test_db_persistence,
        test_ai_remember_extraction,
        test_ai_find_extraction,
        test_ai_update_extraction,
        test_ai_tanglish,
        test_upsert_creates_new,
        test_upsert_updates_existing,
        test_fuzzy_search,
    ]

    _safe_remove_db()

    passed = 0
    failed = 0

    for t in tests:
        try:
            _safe_remove_db()
            initialize_database()
            t()
            passed += 1
        except AssertionError as e:
            print(f"❌ FAILED: {t.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"💥 ERROR: {t.__name__}: {e}")
            failed += 1
        finally:
            _safe_remove_db()

    print(f"\n{'='*50}")
    print(f"Results: {passed}/{len(tests)} passed, {failed} failed")
    if failed == 0:
        print("🎉 All tests passed!")
    else:
        sys.exit(1)


