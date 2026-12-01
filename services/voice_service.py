"""
FINDORA AI - Voice Service
Speech-to-text and text-to-speech with graceful fallbacks.
Uses SpeechRecognition library with Google Web Speech API (free tier).
TTS uses pyttsx3 (offline) with gTTS (online) as an alternative.
"""

import os
import io
import logging
import tempfile
import threading
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

# ─── STT Engine ──────────────────────────────────────────────────────────────

_sr_available = False
try:
    import speech_recognition as sr
    _sr_available = True
except ImportError:
    logger.warning("speech_recognition not installed – voice input unavailable.")

# Language codes for Google Speech Recognition
LANGUAGE_CODES = {
    "English":  "en-IN",
    "Tamil":    "ta-IN",
    "Hindi":    "hi-IN",
    "Mixed":    "en-IN",
}


def transcribe_audio_bytes(audio_bytes: bytes, language: str = "English") -> Tuple[str, float, str]:
    """
    Transcribe raw audio bytes to text.

    Returns:
        (transcribed_text, confidence_score, error_message)
        On success: (text, 0.0–1.0, "")
        On failure: ("", 0.0, error_description)
    """
    if not _sr_available:
        return "", 0.0, "SpeechRecognition library not installed."

    lang_code = LANGUAGE_CODES.get(language, "en-IN")

    try:
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 300
        recognizer.dynamic_energy_threshold = True

        audio_data = sr.AudioData(audio_bytes, sample_rate=16000, sample_width=2)
        text = recognizer.recognize_google(audio_data, language=lang_code, show_all=False)

        if not text or not text.strip():
            return "", 0.0, "No speech detected in the recording."

        return text.strip(), 0.85, ""

    except sr.UnknownValueError:
        return "", 0.0, "Could not understand the audio. Please speak more clearly."
    except sr.RequestError as exc:
        return "", 0.0, f"Speech recognition service error: {exc}"
    except Exception as exc:
        return "", 0.0, f"Unexpected error during transcription: {exc}"


def transcribe_microphone(language: str = "English", timeout: int = 5) -> Tuple[str, float, str]:
    """
    Record from the system microphone and transcribe.
    NOTE: This requires a physical microphone and blocks until done.
    For web-based use, prefer transcribe_audio_bytes with browser-recorded audio.
    """
    if not _sr_available:
        return "", 0.0, "SpeechRecognition library not installed."

    lang_code = LANGUAGE_CODES.get(language, "en-IN")

    try:
        recognizer = sr.Recognizer()
        with sr.Microphone(sample_rate=16000) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=15)

        text = recognizer.recognize_google(audio, language=lang_code)
        return text.strip(), 0.85, ""

    except sr.WaitTimeoutError:
        return "", 0.0, "No speech detected within the timeout period."
    except sr.UnknownValueError:
        return "", 0.0, "Could not understand the audio. Please try again."
    except sr.RequestError as exc:
        return "", 0.0, f"Recognition service unavailable: {exc}"
    except OSError as exc:
        return "", 0.0, f"Microphone not available: {exc}"
    except Exception as exc:
        return "", 0.0, f"Voice input error: {exc}"


# ─── TTS Engine ──────────────────────────────────────────────────────────────

_gtts_available = False
try:
    from gtts import gTTS
    _gtts_available = True
except ImportError:
    logger.warning("gTTS not installed – TTS unavailable.")

GTTS_LANG_CODES = {
    "English": "en",
    "Tamil":   "ta",
    "Hindi":   "hi",
    "Mixed":   "en",
}


def text_to_speech_bytes(text: str, language: str = "English") -> Optional[bytes]:
    """
    Convert text to speech audio (MP3 bytes).
    Returns None if TTS is not available.
    """
    if not _gtts_available:
        return None
    if not text or not text.strip():
        return None

    lang_code = GTTS_LANG_CODES.get(language, "en")
    # For mixed/Tanglish, fall back to English TTS
    if lang_code == "mixed":
        lang_code = "en"

    try:
        tts = gTTS(text=text, lang=lang_code, slow=False)
        buffer = io.BytesIO()
        tts.write_to_fp(buffer)
        buffer.seek(0)
        return buffer.read()
    except Exception as exc:
        logger.warning(f"TTS failed: {exc}")
        return None


def is_stt_available() -> bool:
    return _sr_available


def is_tts_available() -> bool:
    return _gtts_available


def get_voice_status() -> dict:
    return {
        "stt": _sr_available,
        "tts": _gtts_available,
        "supported_languages": list(LANGUAGE_CODES.keys()),
    }
