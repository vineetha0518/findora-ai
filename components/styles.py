"""
FINDORA AI - Custom CSS Styles
Premium, modern UI with indigo/violet accent theme.
"""


def get_custom_css() -> str:
    return """
<style>
/* ── Fonts ───────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Poppins:wght@600;700;800&display=swap');

/* ── Root Variables ──────────────────────────────────────────────────── */
:root {
  --primary:     #6366f1;
  --primary-dark:#4f46e5;
  --primary-light:#a5b4fc;
  --accent:      #8b5cf6;
  --success:     #10b981;
  --warning:     #f59e0b;
  --danger:      #ef4444;
  --bg-main:     #f8f9ff;
  --bg-card:     #ffffff;
  --bg-card2:    #f1f5f9;
  --text-primary:#1e1b4b;
  --text-secondary:#64748b;
  --border:      #e2e8f0;
  --shadow-sm:   0 1px 3px rgba(99,102,241,0.08);
  --shadow-md:   0 4px 16px rgba(99,102,241,0.12);
  --shadow-lg:   0 8px 32px rgba(99,102,241,0.16);
  --radius:      16px;
  --radius-sm:   10px;
}

/* ── Global Reset ────────────────────────────────────────────────────── */
html, body, [class*="css"] {
  font-family: 'Inter', sans-serif !important;
  background-color: var(--bg-main) !important;
  color: var(--text-primary) !important;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden !important; }
.block-container {
  padding-top: 1.5rem !important;
  padding-bottom: 3rem !important;
  max-width: 920px !important;
}

/* ── Hero Header ─────────────────────────────────────────────────────── */
.findora-hero {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
  border-radius: 24px;
  padding: 2.5rem 2rem 2rem;
  text-align: center;
  margin-bottom: 2rem;
  box-shadow: var(--shadow-lg);
  position: relative;
  overflow: hidden;
}
.findora-hero::before {
  content: '';
  position: absolute;
  top: -50%; left: -20%;
  width: 60%; height: 200%;
  background: rgba(255,255,255,0.05);
  transform: rotate(-15deg);
  pointer-events: none;
}
.findora-logo {
  font-family: 'Poppins', sans-serif !important;
  font-size: 2.8rem !important;
  font-weight: 800 !important;
  color: white !important;
  letter-spacing: -1px;
  margin: 0 !important;
  line-height: 1.1 !important;
}
.findora-logo span { color: #fde68a; }
.findora-tagline {
  font-size: 1.05rem !important;
  color: rgba(255,255,255,0.88) !important;
  margin-top: 0.4rem !important;
  letter-spacing: 2px;
  text-transform: uppercase;
  font-weight: 500 !important;
}
.findora-founder {
  font-size: 0.82rem !important;
  color: rgba(255,255,255,0.65) !important;
  margin-top: 0.8rem !important;
}

/* ── Cards ───────────────────────────────────────────────────────────── */
.findora-card {
  background: var(--bg-card);
  border-radius: var(--radius);
  padding: 1.5rem;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border);
  margin-bottom: 1.2rem;
  transition: box-shadow 0.2s ease, transform 0.2s ease;
}
.findora-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

/* ── Action Tabs ─────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
  gap: 8px;
  background: var(--bg-card2);
  padding: 6px;
  border-radius: 14px;
  border: none !important;
}
.stTabs [data-baseweb="tab"] {
  border-radius: 10px !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  color: var(--text-secondary) !important;
  background: transparent !important;
  padding: 0.5rem 1.2rem !important;
  transition: all 0.2s !important;
}
.stTabs [aria-selected="true"] {
  background: var(--primary) !important;
  color: white !important;
  box-shadow: 0 2px 8px rgba(99,102,241,0.3) !important;
}

/* ── Buttons ─────────────────────────────────────────────────────────── */
.stButton > button {
  border-radius: 12px !important;
  font-weight: 600 !important;
  transition: all 0.2s ease !important;
  border: none !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--primary), var(--accent)) !important;
  color: white !important;
  box-shadow: 0 2px 8px rgba(99,102,241,0.35) !important;
}
.stButton > button[kind="primary"]:hover {
  box-shadow: 0 4px 16px rgba(99,102,241,0.45) !important;
  transform: translateY(-1px) !important;
}
.stButton > button[kind="secondary"] {
  background: var(--bg-card2) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--border) !important;
}

/* ── Microphone Button ───────────────────────────────────────────────── */
.mic-btn-container { text-align: center; margin: 1.5rem 0; }
.mic-pulse {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 90px; height: 90px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--primary), var(--accent));
  box-shadow: 0 0 0 0 rgba(99,102,241,0.4);
  animation: pulse 2.5s infinite;
  cursor: pointer;
  font-size: 2.2rem;
  color: white;
  border: none;
  transition: transform 0.15s;
}
.mic-pulse:hover { transform: scale(1.06); }
.mic-pulse.recording {
  background: linear-gradient(135deg, #ef4444, #dc2626) !important;
  animation: pulse-fast 0.8s infinite;
}
@keyframes pulse {
  0%   { box-shadow: 0 0 0 0 rgba(99,102,241,0.5); }
  70%  { box-shadow: 0 0 0 20px rgba(99,102,241,0); }
  100% { box-shadow: 0 0 0 0 rgba(99,102,241,0); }
}
@keyframes pulse-fast {
  0%   { box-shadow: 0 0 0 0 rgba(239,68,68,0.6); }
  70%  { box-shadow: 0 0 0 16px rgba(239,68,68,0); }
  100% { box-shadow: 0 0 0 0 rgba(239,68,68,0); }
}

/* ── Memory Cards ────────────────────────────────────────────────────── */
.memory-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1rem 1.2rem;
  margin-bottom: 0.8rem;
  display: flex;
  align-items: flex-start;
  gap: 0.9rem;
  transition: box-shadow 0.2s, border-color 0.2s;
}
.memory-card:hover {
  box-shadow: var(--shadow-md);
  border-color: var(--primary-light);
}
.memory-icon {
  font-size: 1.8rem;
  flex-shrink: 0;
  line-height: 1;
}
.memory-info { flex: 1; min-width: 0; }
.memory-item {
  font-weight: 700;
  font-size: 1rem;
  color: var(--text-primary);
  margin-bottom: 0.15rem;
}
.memory-location {
  font-size: 0.88rem;
  color: var(--text-secondary);
  margin-bottom: 0.3rem;
}
.memory-location span {
  color: var(--primary-dark);
  font-weight: 500;
}
.memory-meta {
  font-size: 0.75rem;
  color: #94a3b8;
}
.memory-lang {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 20px;
  font-size: 0.72rem;
  font-weight: 600;
  background: #ede9fe;
  color: var(--accent);
  margin-left: 6px;
  vertical-align: middle;
}

/* ── Status Badges ───────────────────────────────────────────────────── */
.badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.3px;
}
.badge-success { background: #d1fae5; color: #065f46; }
.badge-warning { background: #fef3c7; color: #92400e; }
.badge-info    { background: #dbeafe; color: #1e40af; }
.badge-danger  { background: #fee2e2; color: #991b1b; }

/* ── Result Box ──────────────────────────────────────────────────────── */
.result-box {
  border-radius: 14px;
  padding: 1.2rem 1.4rem;
  margin-top: 1rem;
  border-left: 4px solid;
  animation: slideIn 0.3s ease;
}
.result-success { background: #f0fdf4; border-color: var(--success); }
.result-warning { background: #fffbeb; border-color: var(--warning); }
.result-error   { background: #fef2f2; border-color: var(--danger); }
.result-info    { background: #eff6ff; border-color: #3b82f6; }

@keyframes slideIn {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ── Inputs ──────────────────────────────────────────────────────────── */
.stTextInput input, .stTextArea textarea {
  border-radius: 12px !important;
  border: 1.5px solid var(--border) !important;
  font-family: 'Inter', sans-serif !important;
  transition: border-color 0.2s !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
  border-color: var(--primary) !important;
  box-shadow: 0 0 0 3px rgba(99,102,241,0.12) !important;
}
.stSelectbox select, div[data-baseweb="select"] {
  border-radius: 12px !important;
}

/* ── Section Headers ─────────────────────────────────────────────────── */
.section-header {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* ── Stats Row ───────────────────────────────────────────────────────── */
.stat-card {
  background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 100%);
  border-radius: 14px;
  padding: 1rem 1.2rem;
  text-align: center;
  color: white;
}
.stat-number { font-size: 2rem; font-weight: 800; line-height: 1; }
.stat-label  { font-size: 0.8rem; opacity: 0.85; margin-top: 0.2rem; }

/* ── Engine Badge ────────────────────────────────────────────────────── */
.engine-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 20px;
  font-size: 0.72rem;
  font-weight: 600;
  background: #ede9fe;
  color: #5b21b6;
}

/* ── Divider ─────────────────────────────────────────────────────────── */
hr { border: none; border-top: 1px solid var(--border) !important; margin: 1.5rem 0; }

/* ── Responsive ──────────────────────────────────────────────────────── */
@media (max-width: 600px) {
  .findora-logo { font-size: 2rem !important; }
  .block-container { padding: 1rem 0.5rem !important; }
  .mic-pulse { width: 76px; height: 76px; font-size: 1.8rem; }
}
</style>
"""


def hero_html(total_memories: int = 0) -> str:
    """Render the hero banner."""
    return f"""
<div class="findora-hero">
  <div class="findora-logo">FINDORA <span>AI</span></div>
  <div class="findora-tagline">Remember · Speak · Find</div>
  <div class="findora-founder">
    by <strong>Vineetha V</strong> · Panimalar Engineering College · Tamil Nadu, India
  </div>
</div>
"""


def memory_card_html(memory: dict, icon: str = "📦") -> str:
    """Render a single memory as a styled HTML card."""
    from datetime import datetime

    def fmt_date(ts: str) -> str:
        try:
            dt = datetime.fromisoformat(ts)
            return dt.strftime("%d %b %Y, %I:%M %p")
        except Exception:
            return ts or "—"

    lang_labels = {"en": "English", "ta": "Tamil", "hi": "Hindi", "mixed": "Mixed"}
    lang_label = lang_labels.get(memory.get("language", "en"), "English")

    updated = fmt_date(memory.get("updated_at", ""))
    created = fmt_date(memory.get("created_at", ""))

    return f"""
<div class="memory-card">
  <div class="memory-icon">{icon}</div>
  <div class="memory-info">
    <div class="memory-item">{memory.get('item_name', '')}</div>
    <div class="memory-location">📍 <span>{memory.get('location', '')}</span></div>
    <div class="memory-meta">
      Saved {created}
      {f'· Updated {updated}' if updated != created else ''}
      <span class="memory-lang">{lang_label}</span>
    </div>
  </div>
</div>
"""


ITEM_ICONS = {
    "passport": "🛂", "key": "🔑", "keys": "🔑",
    "medicine": "💊", "tablet": "💊", "pill": "💊",
    "charger": "🔌", "phone": "📱", "mobile": "📱",
    "id": "🪪", "card": "💳", "wallet": "👛",
    "document": "📄", "file": "📁", "folder": "📁", "certificate": "📜",
    "glasses": "👓", "spectacles": "👓",
    "watch": "⌚", "jewel": "💍", "ring": "💍",
    "bag": "👜", "backpack": "🎒", "purse": "👛",
    "book": "📚", "notebook": "📓",
    "default": "📦"
}


def get_item_icon(item_name: str) -> str:
    name_lower = item_name.lower()
    for key, icon in ITEM_ICONS.items():
        if key in name_lower:
            return icon
    return ITEM_ICONS["default"]
