"""
FINDORA AI - Database Manager
Handles all SQLite operations with parameterized queries for safety.
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Any

# Default DB path - can be overridden via environment variable
DB_PATH = os.environ.get("FINDORA_DB_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "findora.db"))


def get_connection() -> sqlite3.Connection:
    """Return a database connection with row_factory for dict-like access."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def initialize_database() -> None:
    """Create tables if they don't exist and seed demo data."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS profiles (
                profile_id   TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                created_at   TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS memories (
                memory_id    INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id   TEXT    NOT NULL DEFAULT 'demo',
                item_name    TEXT    NOT NULL,
                location     TEXT    NOT NULL,
                language     TEXT    NOT NULL DEFAULT 'en',
                raw_input    TEXT,
                notes        TEXT,
                created_at   TEXT    NOT NULL DEFAULT (datetime('now')),
                updated_at   TEXT    NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (profile_id) REFERENCES profiles(profile_id)
            );

            CREATE INDEX IF NOT EXISTS idx_memories_item ON memories(profile_id, item_name);
        """)

        # Ensure demo profile exists
        conn.execute(
            "INSERT OR IGNORE INTO profiles (profile_id, display_name, created_at) VALUES (?, ?, ?)",
            ("demo", "Demo User", datetime.now().isoformat())
        )

        # Seed demo memories if table is empty
        count = conn.execute("SELECT COUNT(*) FROM memories WHERE profile_id = 'demo'").fetchone()[0]
        if count == 0:
            demo_memories = [
                ("demo", "Passport",        "Blue folder inside the bedroom cupboard",    "en",    "My passport is in the blue folder inside the bedroom cupboard."),
                ("demo", "House Keys",       "Hook near the main door",                   "en",    "My house keys are on the hook near the main door."),
                ("demo", "Aadhaar Card",     "Wallet in the handbag",                     "en",    "Aadhaar card is in my wallet in the handbag."),
                ("demo", "Charger",          "Top drawer of the study table",             "en",    "Charger is in the top drawer of the study table."),
                ("demo", "Blood Pressure Medicine", "Second shelf of the medicine cabinet", "en", "Blood pressure medicine is on the second shelf of the medicine cabinet."),
                ("demo", "College ID",       "Front pocket of the black backpack",        "en",    "My college ID is in the front pocket of my black backpack."),
                ("demo", "Driving Licence",  "Red file folder on the shelf",              "en",    "Driving licence is in the red file folder on the shelf."),
                ("demo", "Scissors",         "Kitchen drawer next to the sink",           "en",    "Scissors are in the kitchen drawer next to the sink."),
            ]
            conn.executemany(
                "INSERT INTO memories (profile_id, item_name, location, language, raw_input) VALUES (?, ?, ?, ?, ?)",
                demo_memories
            )
        conn.commit()


# ─── CRUD ────────────────────────────────────────────────────────────────────

def save_memory(profile_id: str, item_name: str, location: str,
                language: str = "en", raw_input: str = "", notes: str = "") -> int:
    """Insert a new memory. Returns the new memory_id."""
    now = datetime.now().isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO memories (profile_id, item_name, location, language, raw_input, notes, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (profile_id, item_name.strip(), location.strip(), language, raw_input, notes, now, now)
        )
        conn.commit()
        return cur.lastrowid


def find_memory(profile_id: str, item_name: str) -> List[Dict[str, Any]]:
    """Search memories by item name (case-insensitive, partial match)."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT * FROM memories
               WHERE profile_id = ? AND item_name LIKE ?
               ORDER BY updated_at DESC""",
            (profile_id, f"%{item_name.strip()}%")
        ).fetchall()
        return [dict(row) for row in rows]


def get_all_memories(profile_id: str) -> List[Dict[str, Any]]:
    """Return all memories for a profile, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM memories WHERE profile_id = ? ORDER BY updated_at DESC",
            (profile_id,)
        ).fetchall()
        return [dict(row) for row in rows]


def update_memory(memory_id: int, location: str, notes: str = "") -> bool:
    """Update the location (and optionally notes) of an existing memory."""
    now = datetime.now().isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE memories SET location = ?, notes = ?, updated_at = ? WHERE memory_id = ?",
            (location.strip(), notes, now, memory_id)
        )
        conn.commit()
        return cur.rowcount > 0


def delete_memory(memory_id: int) -> bool:
    """Delete a memory by ID. Returns True if a row was deleted."""
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM memories WHERE memory_id = ?", (memory_id,))
        conn.commit()
        return cur.rowcount > 0


def get_memory_by_id(memory_id: int) -> Optional[Dict[str, Any]]:
    """Fetch a single memory by its primary key."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM memories WHERE memory_id = ?", (memory_id,)).fetchone()
        return dict(row) if row else None


def search_memories_fuzzy(profile_id: str, query: str) -> List[Dict[str, Any]]:
    """Broad search across item_name, location, and notes."""
    q = f"%{query.strip()}%"
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT * FROM memories
               WHERE profile_id = ? AND (item_name LIKE ? OR location LIKE ? OR notes LIKE ?)
               ORDER BY updated_at DESC""",
            (profile_id, q, q, q)
        ).fetchall()
        return [dict(row) for row in rows]


def upsert_memory(profile_id: str, item_name: str, location: str,
                  language: str = "en", raw_input: str = "") -> Dict[str, Any]:
    """
    If a memory with this item_name exists for the profile, update it.
    Otherwise, create a new one. Returns a dict with action and memory_id.
    """
    existing = find_memory(profile_id, item_name)
    # Exact match check
    exact = [m for m in existing if m["item_name"].lower() == item_name.lower().strip()]
    if exact:
        mem = exact[0]
        update_memory(mem["memory_id"], location)
        return {"action": "updated", "memory_id": mem["memory_id"], "item_name": item_name}
    else:
        mid = save_memory(profile_id, item_name, location, language, raw_input)
        return {"action": "created", "memory_id": mid, "item_name": item_name}
