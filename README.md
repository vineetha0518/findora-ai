# 🔍 FINDORA AI — Remember. Speak. Find.

> **A multilingual, voice-first household memory assistant for Indian users.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-red?logo=streamlit)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 🌟 Overview

**FINDORA AI** helps Indian users remember where they stored everyday belongings through natural speech in English, Tamil, Hindi, Tanglish, and Hinglish.

| Action | Example |
|---|---|
| **Remember** | *"My passport is in the blue folder inside the bedroom cupboard."* |
| **Find** | *"Where is my passport?"* |
| **Update** | *"I moved my passport to the study table drawer."* |

Built by **Vineetha V**, Panimalar Engineering College, Tamil Nadu, India.

---

## ✨ Features

- 🎙️ **Voice-first input** — speak naturally in your language
- 🧠 **AI-powered extraction** — Google Gemini 1.5 Flash detects intent and extracts entities
- 📋 **Rule-based fallback** — works fully offline without an API key
- 🌐 **Multilingual** — English, Tamil, Hindi, Tanglish, Hinglish
- 🔊 **Text-to-speech** — responses spoken back to you
- 💾 **Persistent SQLite** — data survives restarts
- 🎨 **Premium UI** — custom indigo/violet theme, responsive, mobile-friendly
- 🐳 **Docker ready** — one-command deployment

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit + Custom CSS/JS |
| AI Engine | Google Gemini 1.5 Flash |
| STT | Google Web Speech API (SpeechRecognition) |
| TTS | gTTS (Google Text-to-Speech) |
| Database | SQLite 3 |
| Container | Docker + Docker Compose |
| Language | Python 3.11+ |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip
- (Optional) Google Gemini API key from [Google AI Studio](https://aistudio.google.com)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/findora-ai.git
cd findora-ai
```

### 2. Create Virtual Environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY (optional but recommended)
```

`.env` file:
```env
GEMINI_API_KEY=your_actual_api_key_here
FINDORA_DB_PATH=data/findora.db
```

> **Note:** The app works without the API key using its rule-based fallback engine.

### 5. Run Locally

```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 🐳 Docker Deployment

### Build the Image

```bash
docker build -t findora-ai .
```

### Run with Environment File

```bash
docker run -p 8501:8501 --env-file .env -v findora_data:/app/data findora-ai
```

### Using Docker Compose

```bash
docker-compose up -d
```

Access at **http://localhost:8501**

Stop the container:
```bash
docker-compose down
```

---

## 🧪 Running Tests

```bash
# Run all tests
python tests/test_findora.py

# Or with pytest (verbose)
python -m pytest tests/ -v
```

**Test coverage:**
1. ✅ Save a new item
2. ✅ Retrieve a saved item
3. ✅ Update an existing location
4. ✅ Verify updated location
5. ✅ Delete an item
6. ✅ Search for unknown item
7. ✅ Handle ambiguous items
8. ✅ Handle empty input
9. ✅ Text fallback works
10. ✅ Database persistence

---

## 📱 Usage Examples

### English
```
"My passport is in the blue folder inside the bedroom cupboard."
"Where is my passport?"
"I moved my passport to the study table."
```

### Tamil / Tanglish
```
"Passport blue folder-la irukku."
"My keys hall table-la vechirukken."
"College ID front pocket-la irukku."
```

### Hindi / Hinglish
```
"Mera passport almirah mein hai."
"Meri keys kahaa hai?"
"Mera ID bag ke andar hai."
```

---

## 🗂️ Project Structure

```
findora-ai/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container configuration
├── docker-compose.yml      # Multi-service Docker setup
├── .env.example            # Environment template
├── .gitignore
├── README.md
├── .streamlit/
│   └── config.toml         # Streamlit theme & server config
├── database/
│   ├── __init__.py
│   └── db_manager.py       # SQLite CRUD operations
├── services/
│   ├── __init__.py
│   ├── ai_service.py       # Gemini AI + rule-based extraction
│   ├── voice_service.py    # STT + TTS
│   └── memory_service.py   # Business logic orchestration
├── components/
│   ├── __init__.py
│   ├── styles.py           # Custom CSS + HTML components
│   └── voice_input.py      # Voice recorder component
├── assets/                 # Images and static files
├── data/                   # SQLite database (auto-created)
└── tests/
    ├── __init__.py
    └── test_findora.py     # Test suite
```

---

## ⚠️ Limitations

- **Prototype**: Single-profile demo, not a production multi-user system
- **Voice accuracy**: Varies with accent, background noise, and internet quality
- **Gemini API**: Requires internet connection and API key for full AI functionality
- **Indian language STT**: Google Web Speech API has varying accuracy for regional Indian accents
- **Privacy**: Demo uses a shared `demo` profile — not suitable for sensitive personal data

---

## 🔮 Future Scope

- Multi-user authentication (Firebase Auth)
- WhatsApp/SMS integration for elderly users
- Offline STT using Whisper
- Room/zone mapping visualization
- Shared household profiles
- Reminder system ("You haven't found your passport in 3 days")
- Android/iOS app

---

## 📸 Screenshots

> *[Screenshots to be added after recording the demo video]*

---

## 🎬 Demo Script (3 Minutes)

See [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for the full YouTube demo script.

---

## 👩‍💻 Author

**Vineetha V**  
Panimalar Engineering College  
Tamil Nadu, India  
Built for the National Innovation Competition, 2026

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
