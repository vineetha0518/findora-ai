"""
FINDORA AI - Main Streamlit Application
Multilingual Voice-First Household Memory Assistant

Author: Vineetha V
College: Panimalar Engineering College, Tamil Nadu, India
"""

import os
import sys
import logging
import base64
from pathlib import Path
from datetime import datetime

import streamlit as st

# ── Path setup ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

# ── Page Config (MUST be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="FINDORA AI – Remember. Speak. Find.",
    page_icon="🔍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Internal imports ─────────────────────────────────────────────────────────
from database.db_manager import initialize_database, get_all_memories, delete_memory, update_memory
from services.memory_service import handle_user_input, get_all_user_memories, perform_delete, perform_update
from services.ai_service import get_engine_status, is_gemini_available
from services.voice_service import (
    transcribe_audio_bytes, text_to_speech_bytes,
    is_stt_available, is_tts_available, get_voice_status
)
from components.styles import get_custom_css, hero_html, memory_card_html, get_item_icon

# ── Database initialisation ──────────────────────────────────────────────────
initialize_database()

# ── CSS injection ────────────────────────────────────────────────────────────
st.markdown(get_custom_css(), unsafe_allow_html=True)

# ── Session state defaults ───────────────────────────────────────────────────
defaults = {
    "result": None,
    "last_input": "",
    "language": "English",
    "pending_delete": None,
    "pending_edit": None,
    "edit_new_location": "",
    "show_tts": False,
    "tts_text": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

SUPPORTED_LANGUAGES = ["English", "Tamil", "Hindi", "Mixed (Tanglish/Hinglish)"]


# ════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ════════════════════════════════════════════════════════════════════════════

def render_result_box(result: dict):
    """Display the AI processing result in a styled box."""
    if not result:
        return
    status = result.get("status", "unknown")
    message = result.get("message", "")
    extracted = result.get("extracted", {})
    engine = extracted.get("engine", "rules")
    confidence = extracted.get("confidence", 0.0)

    css_class = {
        "success":   "result-success",
        "not_found": "result-warning",
        "error":     "result-error",
        "unknown":   "result-warning",
        "clarify":   "result-info",
    }.get(status, "result-info")

    icon = {
        "success":   "✅",
        "not_found": "❓",
        "error":     "⚠️",
        "unknown":   "🤔",
        "clarify":   "🔍",
    }.get(status, "ℹ️")

    engine_label = "🤖 Gemini AI" if engine == "gemini" else "📋 Rule-based"
    conf_pct = f"{int(confidence * 100)}%"

    st.markdown(f"""
    <div class="result-box {css_class}">
      <strong>{icon} {message}</strong>
      <div style="margin-top:0.5rem; font-size:0.75rem; color:#64748b;">
        Engine: <strong>{engine_label}</strong> · Confidence: <strong>{conf_pct}</strong>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # TTS playback
    if result.get("status") == "success" and is_tts_available():
        lang = result.get("extracted", {}).get("language", "en")
        lang_map = {"en": "English", "ta": "Tamil", "hi": "Hindi", "mixed": "English"}
        tts_lang = lang_map.get(lang, "English")
        # Strip markdown for TTS
        import re
        clean_msg = re.sub(r"\*+", "", message)
        audio_bytes = text_to_speech_bytes(clean_msg, tts_lang)
        if audio_bytes:
            st.audio(audio_bytes, format="audio/mp3")


def process_text_input(user_text: str):
    """Core processing pipeline for text input."""
    if not user_text.strip():
        st.warning("Please enter or speak something first.")
        return
    with st.spinner("🧠 Processing your request..."):
        result = handle_user_input(user_text)
    st.session_state.result = result
    st.session_state.last_input = user_text


def render_memories_table(memories: list, show_actions: bool = True):
    """Render all memories as cards with optional edit/delete buttons."""
    if not memories:
        st.info("No memories saved yet. Try saying 'My passport is in the bedroom cupboard'.")
        return

    for mem in memories:
        icon = get_item_icon(mem.get("item_name", ""))

        col1, col2 = st.columns([6, 2])
        with col1:
            st.markdown(memory_card_html(mem, icon), unsafe_allow_html=True)

        if show_actions:
            with col2:
                st.markdown("<div style='padding-top:14px'>", unsafe_allow_html=True)
                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if st.button("✏️", key=f"edit_{mem['memory_id']}", help="Edit location"):
                        st.session_state.pending_edit = mem["memory_id"]
                        st.session_state.edit_new_location = mem["location"]
                        st.rerun()
                with btn_col2:
                    if st.button("🗑️", key=f"del_{mem['memory_id']}", help="Delete memory"):
                        st.session_state.pending_delete = mem["memory_id"]
                        st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

    # Edit modal
    if st.session_state.pending_edit:
        mem = next((m for m in memories if m["memory_id"] == st.session_state.pending_edit), None)
        if mem:
            st.markdown("---")
            st.markdown(f"**✏️ Edit location for:** {mem['item_name']}")
            new_loc = st.text_input(
                "New location",
                value=st.session_state.edit_new_location,
                key="edit_location_input",
                placeholder="e.g., Top drawer of the study table"
            )
            ecol1, ecol2 = st.columns(2)
            with ecol1:
                if st.button("💾 Save Changes", type="primary", key="save_edit"):
                    if new_loc.strip():
                        perform_update(mem["memory_id"], new_loc.strip())
                        st.session_state.pending_edit = None
                        st.success(f"✅ Updated! **{mem['item_name']}** is now at: {new_loc}")
                        st.rerun()
                    else:
                        st.warning("Location cannot be empty.")
            with ecol2:
                if st.button("❌ Cancel", key="cancel_edit"):
                    st.session_state.pending_edit = None
                    st.rerun()

    # Delete confirmation
    if st.session_state.pending_delete:
        mem = next((m for m in memories if m["memory_id"] == st.session_state.pending_delete), None)
        if mem:
            st.markdown("---")
            st.warning(f"⚠️ Are you sure you want to delete the memory for **{mem['item_name']}**?")
            dcol1, dcol2 = st.columns(2)
            with dcol1:
                if st.button("🗑️ Yes, Delete", type="primary", key="confirm_delete"):
                    perform_delete(mem["memory_id"])
                    st.session_state.pending_delete = None
                    st.success(f"✅ Deleted memory for **{mem['item_name']}**.")
                    st.rerun()
            with dcol2:
                if st.button("↩️ Cancel", key="cancel_delete"):
                    st.session_state.pending_delete = None
                    st.rerun()


# ════════════════════════════════════════════════════════════════════════════
#  HEADER
# ════════════════════════════════════════════════════════════════════════════

memories = get_all_user_memories()
st.markdown(hero_html(len(memories)), unsafe_allow_html=True)

# Status bar
engine_status = get_engine_status()
voice_status = get_voice_status()

scol1, scol2, scol3, scol4 = st.columns(4)
with scol1:
    st.metric("💾 Memories Saved", len(memories))
with scol2:
    st.metric("🤖 AI Engine", "Gemini" if is_gemini_available() else "Rule-based")
with scol3:
    st.metric("🎙️ Voice Input", "✅ Ready" if voice_status["stt"] else "⚠️ Text mode")
with scol4:
    st.metric("🔊 Voice Output", "✅ Ready" if voice_status["tts"] else "⚠️ Off")

st.markdown("---")

# Language selector
language = st.selectbox(
    "🌐 Language",
    SUPPORTED_LANGUAGES,
    index=SUPPORTED_LANGUAGES.index(st.session_state.language)
        if st.session_state.language in SUPPORTED_LANGUAGES else 0,
    key="lang_selector",
    help="Select your preferred language for voice input and responses"
)
st.session_state.language = language


# ════════════════════════════════════════════════════════════════════════════
#  MAIN TABS
# ════════════════════════════════════════════════════════════════════════════

tab_remember, tab_find, tab_all, tab_about = st.tabs(
    ["🧠 Remember", "🔍 Find / Update", "📚 My Memories", "ℹ️ About"]
)


# ── TAB 1: REMEMBER ──────────────────────────────────────────────────────────
with tab_remember:
    st.markdown('<div class="section-header">🧠 Save a New Memory</div>', unsafe_allow_html=True)
    st.markdown(
        "Tell FINDORA AI where you kept something. Use natural speech or type below.",
        help="Example: 'My passport is in the blue folder inside the bedroom cupboard'"
    )

    # Voice recording section
    st.markdown('<div class="findora-card">', unsafe_allow_html=True)
    st.markdown("**🎙️ Voice Input**")

    voice_col, text_col = st.columns([1, 1])
    with voice_col:
        try:
            from audiorecorder import audiorecorder
            audio = audiorecorder(
                start_prompt="🎙️ Start Recording",
                stop_prompt="⏹️ Stop Recording",
                pause_prompt="",
                key="remember_recorder"
            )
            if len(audio) > 0:
                import io as _io
                buf = _io.BytesIO()
                audio.export(buf, format="wav")
                buf.seek(0)
                audio_bytes = buf.read()

                lang_key = language.split(" ")[0]
                with st.spinner("🎧 Transcribing..."):
                    text, conf, err = transcribe_audio_bytes(audio_bytes, lang_key)

                if text:
                    st.success(f"📝 Heard: *\"{text}\"*")
                    if conf < 0.6:
                        st.warning("⚠️ Low confidence — please verify or correct below.")
                    process_text_input(text)
                elif err:
                    st.error(f"❌ {err}")
                    st.info("💡 Please type your memory below instead.")
        except ImportError:
            st.info("📦 For voice recording, install: `pip install streamlit-audiorecorder`")

    with text_col:
        st.markdown("**or type here:**")

    # Text input fallback
    remember_text = st.text_area(
        "Type what you want to remember",
        placeholder=(
            "Examples:\n"
            "• My passport is in the blue folder inside the bedroom cupboard\n"
            "• College ID front pocket-la irukku (Tamil)\n"
            "• Mera passport almirah mein hai (Hindi)"
        ),
        height=120,
        key="remember_input",
        label_visibility="collapsed"
    )

    r_col1, r_col2 = st.columns([2, 1])
    with r_col1:
        if st.button("💾 Remember This", type="primary", key="remember_btn", use_container_width=True):
            process_text_input(remember_text)
    with r_col2:
        if st.button("🗑️ Clear", key="remember_clear", use_container_width=True):
            st.session_state.result = None
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    # Result display
    render_result_box(st.session_state.result)

    # Show saved records if result is success/update
    if (st.session_state.result and
            st.session_state.result.get("status") == "success" and
            st.session_state.result.get("data")):
        with st.expander("📋 Saved Record", expanded=True):
            render_memories_table(st.session_state.result["data"], show_actions=False)

    st.markdown("---")
    st.markdown("**💡 Examples you can say:**")
    examples = [
        ("English",  "My college ID is inside the front pocket of my black backpack."),
        ("Tamil",    "Passport blue folder-la irukku."),
        ("Hindi",    "Mera ID bag ke andar hai."),
        ("Tanglish", "My keys hall table-la vechirukken."),
    ]
    for lang_ex, ex in examples:
        st.markdown(f"> 🗣️ **[{lang_ex}]** *{ex}*")


# ── TAB 2: FIND / UPDATE ─────────────────────────────────────────────────────
with tab_find:
    st.markdown('<div class="section-header">🔍 Find or Update a Memory</div>', unsafe_allow_html=True)
    st.markdown(
        "Ask FINDORA AI where something is, or tell it you've moved something.",
    )

    st.markdown('<div class="findora-card">', unsafe_allow_html=True)

    # Voice for find
    try:
        from audiorecorder import audiorecorder
        find_audio = audiorecorder(
            start_prompt="🎙️ Ask with Voice",
            stop_prompt="⏹️ Stop",
            pause_prompt="",
            key="find_recorder"
        )
        if len(find_audio) > 0:
            import io as _io
            buf = _io.BytesIO()
            find_audio.export(buf, format="wav")
            buf.seek(0)
            find_bytes = buf.read()
            lang_key = language.split(" ")[0]
            with st.spinner("🎧 Transcribing..."):
                text, conf, err = transcribe_audio_bytes(find_bytes, lang_key)
            if text:
                st.success(f"📝 Heard: *\"{text}\"*")
                process_text_input(text)
            elif err:
                st.error(f"❌ {err}")
    except ImportError:
        pass

    find_text = st.text_input(
        "Ask or update",
        placeholder="e.g. Where is my passport?  /  I moved my keys to the bedroom.",
        key="find_input"
    )

    f_col1, f_col2 = st.columns([2, 1])
    with f_col1:
        if st.button("🔍 Find / Update", type="primary", key="find_btn", use_container_width=True):
            process_text_input(find_text)
    with f_col2:
        if st.button("🗑️ Clear", key="find_clear", use_container_width=True):
            st.session_state.result = None
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    render_result_box(st.session_state.result)

    # If multiple matches found, show them
    if (st.session_state.result and
            st.session_state.result.get("status") in ("success", "clarify", "not_found") and
            st.session_state.result.get("data")):
        with st.expander("📋 Matching Records", expanded=True):
            render_memories_table(st.session_state.result["data"], show_actions=True)

    st.markdown("---")
    st.markdown("**💡 Try asking:**")
    find_examples = [
        "Where is my passport?",
        "Where did I keep my charger?",
        "I moved my college ID to the study table.",
        "Naan keys enga vechuruken? (Tamil)",
        "Meri keys kahan hai? (Hindi)",
    ]
    for ex in find_examples:
        st.markdown(f"> 🗣️ *{ex}*")


# ── TAB 3: MY MEMORIES ───────────────────────────────────────────────────────
with tab_all:
    st.markdown('<div class="section-header">📚 All Saved Memories</div>', unsafe_allow_html=True)

    all_mems = get_all_user_memories()

    if all_mems:
        # Stats
        lang_counts = {}
        for m in all_mems:
            lang_counts[m.get("language", "en")] = lang_counts.get(m.get("language", "en"), 0) + 1

        s1, s2, s3 = st.columns(3)
        with s1:
            st.markdown(f"""
            <div class="stat-card">
              <div class="stat-number">{len(all_mems)}</div>
              <div class="stat-label">Total Memories</div>
            </div>
            """, unsafe_allow_html=True)
        with s2:
            st.markdown(f"""
            <div class="stat-card">
              <div class="stat-number">{lang_counts.get('en', 0)}</div>
              <div class="stat-label">English</div>
            </div>
            """, unsafe_allow_html=True)
        with s3:
            mixed = lang_counts.get('ta', 0) + lang_counts.get('hi', 0) + lang_counts.get('mixed', 0)
            st.markdown(f"""
            <div class="stat-card">
              <div class="stat-number">{mixed}</div>
              <div class="stat-label">Tamil/Hindi/Mixed</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Search filter
        search_query = st.text_input(
            "🔎 Filter memories",
            placeholder="Type to filter by item name or location...",
            key="memory_search"
        )

        if search_query.strip():
            from database.db_manager import search_memories_fuzzy
            filtered = search_memories_fuzzy("demo", search_query)
            st.caption(f"Showing {len(filtered)} result(s) for '{search_query}'")
        else:
            filtered = all_mems

        render_memories_table(filtered, show_actions=True)

    else:
        st.markdown("""
        <div class="findora-card" style="text-align:center; padding: 3rem 2rem;">
          <div style="font-size:4rem; margin-bottom:1rem;">📭</div>
          <h3>No memories yet!</h3>
          <p style="color:#64748b;">Go to the <strong>Remember</strong> tab and start saving where you keep things.</p>
        </div>
        """, unsafe_allow_html=True)


# ── TAB 4: ABOUT ─────────────────────────────────────────────────────────────
with tab_about:
    st.markdown("""
    ## 🔍 About FINDORA AI

    **FINDORA AI** is a multilingual, voice-first household memory assistant designed for Indian users.

    ### 🎯 Mission
    Help people — especially the elderly and those managing busy households — remember where they stored everyday belongings, through natural speech in their own language.

    ### ✨ Features
    | Feature | Status |
    |---|---|
    | Save item locations | ✅ Full |
    | Find saved items | ✅ Full |
    | Update item locations | ✅ Full |
    | Delete memories | ✅ Full |
    | English support | ✅ Full |
    | Tamil / Tanglish | ✅ Full |
    | Hindi / Hinglish | ✅ Full |
    | Voice input (STT) | ✅ When configured |
    | Voice output (TTS) | ✅ When configured |
    | Gemini AI processing | ✅ When API key set |
    | Rule-based fallback | ✅ Always available |

    ### 🛠️ Technology Stack
    - **Frontend:** Streamlit + Custom CSS/JS
    - **Backend:** Python 3.11+
    - **Database:** SQLite (persistent)
    - **AI:** Google Gemini 1.5 Flash
    - **STT:** Google Web Speech API (via SpeechRecognition)
    - **TTS:** gTTS (Google Text-to-Speech)
    - **Container:** Docker

    ### 🔑 Setup Instructions
    1. Set `GEMINI_API_KEY` in your `.env` file for full AI capabilities
    2. Without the API key, the app works with rule-based processing
    3. Voice features require microphone permissions in your browser

    ### ⚠️ Limitations
    - This is a **prototype** — not a production multi-user security system
    - Voice recognition accuracy varies by accent and background noise
    - Internet connection required for Gemini AI and gTTS
    - Currently configured as a **single-profile demo** (profile: `demo`)

    ### 👩‍💻 Creator
    **Vineetha V** · Panimalar Engineering College · Tamil Nadu, India

    *Built for the national-level innovation competition, 2026.*
    """)

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**🔧 System Status**")
        st.write(f"- AI Engine: {get_engine_status()}")
        st.write(f"- Voice Input (STT): {'✅ Available' if is_stt_available() else '⚠️ Not installed'}")
        st.write(f"- Voice Output (TTS): {'✅ Available' if is_tts_available() else '⚠️ Not installed'}")
        st.write(f"- Database: ✅ Connected")
        st.write(f"- Total Memories: {len(memories)}")
    with col2:
        st.markdown("**📦 Data & Privacy**")
        st.markdown("""
        - All data stored locally in SQLite
        - No data sent to external servers (except AI/STT APIs)
        - GEMINI_API_KEY kept in environment variables
        - Demo profile — no real user accounts
        """)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<div style="text-align:center; color:#94a3b8; font-size:0.8rem; padding:0.5rem 0;">'
    '🔍 <strong>FINDORA AI</strong> · Remember. Speak. Find. · '
    'Built by Vineetha V · Panimalar Engineering College · Tamil Nadu, India'
    '</div>',
    unsafe_allow_html=True
)
