"""
FINDORA AI - Voice Input Component
Browser-based audio recording using HTML5 MediaRecorder API.
Works inside Streamlit via st.components.v1.html + streamlit-audiorecorder.
Falls back to text input when audio API is unavailable.
"""

import streamlit as st
from typing import Optional


def render_voice_recorder(language: str = "English") -> Optional[bytes]:
    """
    Render an in-browser voice recorder using the streamlit-audiorecorder package.
    Returns audio bytes if recorded, None otherwise.
    """
    try:
        from audiorecorder import audiorecorder
        audio = audiorecorder(
            start_prompt="🎙️ Click to Record",
            stop_prompt="⏹️ Stop Recording",
            pause_prompt="",
            key="voice_recorder"
        )
        if len(audio) > 0:
            # Export to WAV bytes
            import io
            buf = io.BytesIO()
            audio.export(buf, format="wav")
            buf.seek(0)
            return buf.read()
        return None
    except ImportError:
        st.info("💡 **Voice Tip:** Install `audiorecorder` for browser-based recording: `pip install streamlit-audiorecorder`")
        return None
    except Exception as exc:
        st.warning(f"Voice recorder unavailable: {exc}")
        return None


def render_voice_js_recorder() -> str:
    """
    Pure JS/HTML browser microphone recorder.
    Returns a base64-encoded WAV string via a Streamlit text input.
    This is a simplified component for environments where audiorecorder isn't available.
    """
    recorder_html = """
    <div style="text-align:center; padding: 1rem 0;">
      <button id="micBtn" onclick="toggleRecording()" style="
        width: 80px; height: 80px; border-radius: 50%;
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        border: none; cursor: pointer; font-size: 2rem; color: white;
        box-shadow: 0 4px 16px rgba(99,102,241,0.4);
        transition: all 0.2s ease;
      ">🎙️</button>
      <div id="micStatus" style="margin-top:0.7rem; font-size:0.85rem; color:#6366f1; font-weight:600;">
        Click the microphone to start recording
      </div>
    </div>

    <script>
    let mediaRecorder = null;
    let audioChunks = [];
    let isRecording = false;

    async function toggleRecording() {
      const btn = document.getElementById('micBtn');
      const status = document.getElementById('micStatus');

      if (!isRecording) {
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          mediaRecorder = new MediaRecorder(stream);
          audioChunks = [];

          mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
          mediaRecorder.onstop = async () => {
            const blob = new Blob(audioChunks, { type: 'audio/wav' });
            const reader = new FileReader();
            reader.onloadend = () => {
              const base64 = reader.result.split(',')[1];
              window.parent.postMessage({ type: 'audio_recorded', data: base64 }, '*');
            };
            reader.readAsDataURL(blob);
            stream.getTracks().forEach(t => t.stop());
          };

          mediaRecorder.start();
          isRecording = true;
          btn.textContent = '⏹️';
          btn.style.background = 'linear-gradient(135deg, #ef4444, #dc2626)';
          status.textContent = '🔴 Recording... Click again to stop';
        } catch(err) {
          status.textContent = '❌ Microphone access denied. Please allow microphone access.';
          status.style.color = '#ef4444';
        }
      } else {
        mediaRecorder.stop();
        isRecording = false;
        btn.textContent = '🎙️';
        btn.style.background = 'linear-gradient(135deg, #6366f1, #8b5cf6)';
        status.textContent = '✅ Recording complete! Processing...';
        status.style.color = '#10b981';
      }
    }
    </script>
    """
    return recorder_html
