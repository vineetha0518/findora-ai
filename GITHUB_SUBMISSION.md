# FINDORA AI — GitHub Submission Guide

## Step-by-Step Git Commands

### 1. Initialize the Repository (First Time)

```bash
cd C:\Users\vvine\Downloads\antigravity\findora-ai

git init
git add .
git commit -m "🚀 Initial commit: FINDORA AI - Multilingual Voice Household Memory Assistant

- Complete Streamlit application with 4 tabs (Remember/Find/My Memories/About)
- Google Gemini AI integration with rule-based fallback
- SQLite database with 8 demo memories
- Voice input (STT) and output (TTS) support
- Multilingual: English, Tamil, Hindi, Tanglish, Hinglish
- Docker + Docker Compose configuration
- 17/17 tests passing
- Professional pitch deck (HTML → PDF)
- 3-minute YouTube demo script

By: Vineetha V, Panimalar Engineering College, Tamil Nadu, India"
```

### 2. Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `findora-ai`
3. Description: `🔍 FINDORA AI – Multilingual voice-first household memory assistant for Indian users. Remember. Speak. Find.`
4. Visibility: **Public** (required for competition)
5. Do NOT initialize with README (we have one)
6. Click **Create repository**

### 3. Connect and Push

```bash
git remote add origin https://github.com/YOUR_USERNAME/findora-ai.git
git branch -M main
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

### 4. Add Repository Topics (on GitHub website)

After pushing, go to your repo → click the gear icon next to "About":
- `python`
- `streamlit`
- `gemini-ai`
- `voice-assistant`
- `multilingual`
- `tamil`
- `hindi`
- `sqlite`
- `household-memory`
- `accessibility`

### 5. Verify Upload

Check that these files exist on GitHub:
- [ ] `app.py`
- [ ] `requirements.txt`
- [ ] `Dockerfile`
- [ ] `docker-compose.yml`
- [ ] `.env.example`
- [ ] `README.md`
- [ ] `DEMO_SCRIPT.md`
- [ ] `database/db_manager.py`
- [ ] `services/ai_service.py`
- [ ] `services/voice_service.py`
- [ ] `services/memory_service.py`
- [ ] `components/styles.py`
- [ ] `tests/test_findora.py`

### 6. Add Screenshots to README (Optional)

After recording the demo video:
1. Take screenshots of the app
2. Upload to `assets/screenshots/` folder
3. Update README.md with screenshot links

---

## ⚠️ Important: DO NOT push until confirmed

The `.env` file (with actual API key) is in `.gitignore` and will NOT be pushed.
Only `.env.example` (with placeholder) will be uploaded. ✅

---

## Submission Checklist

- [ ] GitHub repository created and public
- [ ] All code pushed to `main` branch
- [ ] README is complete and accurate
- [ ] YouTube video uploaded (unlisted or public)
- [ ] Pitch deck PDF generated and ready
- [ ] Demo works locally (`streamlit run app.py`)
- [ ] Docker build tested
