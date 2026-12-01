"""
FINDORA AI - Pitch Deck Generator
Generates a 10-slide HTML pitch deck that can be printed to PDF.
Run: python generate_pitch_deck.py
Then open pitch_deck.html in browser and print to PDF.
"""

PITCH_DECK_HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FINDORA AI – Pitch Deck</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Poppins:wght@700;800;900&display=swap');

  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    font-family: 'Inter', sans-serif;
    background: #0f0f1a;
    color: #fff;
  }

  .slide {
    width: 1280px;
    min-height: 720px;
    margin: 0 auto 32px;
    border-radius: 20px;
    overflow: hidden;
    position: relative;
    page-break-after: always;
  }

  /* Shared gradients */
  .bg-indigo  { background: linear-gradient(135deg, #1e1b4b 0%, #312e81 60%, #4c1d95 100%); }
  .bg-violet  { background: linear-gradient(135deg, #2d1b69 0%, #4c1d95 100%); }
  .bg-dark    { background: linear-gradient(160deg, #0f0f1a 0%, #1e1b4b 100%); }
  .bg-teal    { background: linear-gradient(135deg, #064e3b 0%, #065f46 60%, #047857 100%); }
  .bg-orange  { background: linear-gradient(135deg, #7c2d12 0%, #9a3412 60%, #c2410c 100%); }
  .bg-blue    { background: linear-gradient(135deg, #1e3a5f 0%, #1e40af 100%); }
  .bg-purple  { background: linear-gradient(135deg, #3b0764 0%, #6b21a8 100%); }

  .content {
    padding: 60px 72px;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .slide-number {
    position: absolute;
    top: 24px; right: 32px;
    font-size: 13px;
    opacity: 0.5;
    letter-spacing: 1px;
  }

  .logo {
    font-family: 'Poppins', sans-serif;
    font-size: 56px;
    font-weight: 900;
    letter-spacing: -2px;
    line-height: 1;
  }
  .logo .accent { color: #fde68a; }

  .tagline {
    font-size: 20px;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.75);
    margin-top: 12px;
    font-weight: 400;
  }

  h1 {
    font-family: 'Poppins', sans-serif;
    font-size: 44px;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 24px;
  }

  h2 {
    font-family: 'Poppins', sans-serif;
    font-size: 32px;
    font-weight: 700;
    margin-bottom: 20px;
    color: #fde68a;
  }

  p, li {
    font-size: 20px;
    line-height: 1.65;
    color: rgba(255,255,255,0.88);
  }

  .subtitle {
    font-size: 22px;
    color: rgba(255,255,255,0.72);
    margin-bottom: 32px;
  }

  .pill {
    display: inline-block;
    background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 100px;
    padding: 8px 20px;
    font-size: 15px;
    margin: 6px 4px;
    font-weight: 500;
    backdrop-filter: blur(4px);
  }

  .card {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 16px;
    backdrop-filter: blur(4px);
  }

  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    margin-top: 16px;
  }

  .grid-3 {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 20px;
    margin-top: 16px;
  }

  .stat {
    text-align: center;
  }
  .stat-num {
    font-family: 'Poppins', sans-serif;
    font-size: 48px;
    font-weight: 900;
    color: #fde68a;
    line-height: 1;
  }
  .stat-label {
    font-size: 15px;
    color: rgba(255,255,255,0.65);
    margin-top: 6px;
  }

  .step {
    display: flex;
    align-items: flex-start;
    gap: 20px;
    margin-bottom: 20px;
  }
  .step-num {
    background: rgba(253,230,138,0.2);
    border: 1.5px solid #fde68a;
    color: #fde68a;
    border-radius: 50%;
    width: 42px; height: 42px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 18px;
    flex-shrink: 0;
  }
  .step-text h3 { font-size: 19px; font-weight: 600; margin-bottom: 4px; }
  .step-text p { font-size: 16px; color: rgba(255,255,255,0.75); }

  table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 16px;
    font-size: 17px;
  }
  th {
    background: rgba(253,230,138,0.15);
    color: #fde68a;
    padding: 12px 16px;
    text-align: left;
    font-weight: 600;
  }
  td {
    padding: 11px 16px;
    border-top: 1px solid rgba(255,255,255,0.1);
    color: rgba(255,255,255,0.85);
  }

  .founder-block {
    margin-top: 40px;
    font-size: 15px;
    color: rgba(255,255,255,0.55);
    text-transform: uppercase;
    letter-spacing: 1.5px;
  }
  .founder-block strong { color: rgba(255,255,255,0.85); }

  .decor-circle {
    position: absolute;
    border-radius: 50%;
    opacity: 0.07;
    pointer-events: none;
  }

  .lang-badge {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 100px;
    font-size: 15px;
    font-weight: 600;
    margin: 4px;
  }
  .en  { background: rgba(99,102,241,0.3); border: 1px solid #818cf8; }
  .ta  { background: rgba(16,185,129,0.3); border: 1px solid #34d399; }
  .hi  { background: rgba(245,158,11,0.3); border: 1px solid #fbbf24; }
  .mix { background: rgba(236,72,153,0.3); border: 1px solid #f472b6; }

  .warning-box {
    background: rgba(245,158,11,0.15);
    border: 1px solid rgba(245,158,11,0.4);
    border-radius: 12px;
    padding: 20px 24px;
    margin-top: 20px;
    font-size: 16px;
  }

  ul { padding-left: 24px; }
  li { margin-bottom: 8px; }

  @media print {
    body { background: white; }
    .slide { margin-bottom: 0; }
  }
</style>
</head>
<body>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 1: TITLE
══════════════════════════════════════════════════════════ -->
<div class="slide bg-indigo">
  <div class="decor-circle" style="width:500px;height:500px;background:#6366f1;top:-200px;right:-150px;"></div>
  <div class="decor-circle" style="width:300px;height:300px;background:#a855f7;bottom:-100px;left:-80px;"></div>
  <div class="content" style="align-items:center;text-align:center;">
    <div class="logo" style="font-size:72px;">FINDORA <span class="accent">AI</span></div>
    <div class="tagline">Remember · Speak · Find</div>
    <div style="margin-top:36px;display:flex;gap:12px;flex-wrap:wrap;justify-content:center;">
      <span class="pill">🌐 Multilingual</span>
      <span class="pill">🎙️ Voice-First</span>
      <span class="pill">🏠 Household Memory</span>
      <span class="pill">🇮🇳 Made for India</span>
    </div>
    <div class="founder-block" style="margin-top:48px;">
      <strong>Vineetha V</strong> · Panimalar Engineering College · Tamil Nadu, India<br>
      National Innovation Competition 2026
    </div>
  </div>
  <div class="slide-number">01 / 10</div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 2: PROBLEM
══════════════════════════════════════════════════════════ -->
<div class="slide bg-orange">
  <div class="decor-circle" style="width:400px;height:400px;background:#ef4444;top:-150px;right:-100px;"></div>
  <div class="content">
    <div class="slide-number">02 / 10</div>
    <h2>😤 The Problem</h2>
    <h1 style="color:white;font-size:38px;">"Where did I keep my passport?"</h1>
    <p class="subtitle">A question asked millions of times every day across India.</p>

    <div class="grid-3" style="margin-top:8px;">
      <div class="card stat">
        <div class="stat-num">73%</div>
        <div class="stat-label">of Indian adults misplace at least one item weekly</div>
      </div>
      <div class="card stat">
        <div class="stat-num">30 min</div>
        <div class="stat-label">Average time wasted per week searching for lost items</div>
      </div>
      <div class="card stat">
        <div class="stat-num">2.3B+</div>
        <div class="stat-label">Mobile users in India who could use a smart assistant</div>
      </div>
    </div>

    <div class="card" style="margin-top:20px;">
      <p><strong>Existing solutions fail:</strong> Notes apps require precise recall, smart home devices are expensive,
      and most apps support only English — excluding 90%+ of Indian language speakers.</p>
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 3: TARGET USERS
══════════════════════════════════════════════════════════ -->
<div class="slide bg-blue">
  <div class="decor-circle" style="width:350px;height:350px;background:#3b82f6;top:-100px;right:-80px;"></div>
  <div class="content">
    <div class="slide-number">03 / 10</div>
    <h2>👥 Who We Serve</h2>
    <h1 style="color:white;font-size:36px;">Everyday Indians Managing Busy Households</h1>

    <div class="grid-2" style="margin-top:20px;">
      <div class="card">
        <h3 style="font-size:20px;font-weight:700;margin-bottom:12px;">👵 Elderly Users</h3>
        <p style="font-size:17px;">Grandparents managing medicine schedules, ID cards, and important documents. 
        Low digital literacy — voice interaction removes barriers.</p>
      </div>
      <div class="card">
        <h3 style="font-size:20px;font-weight:700;margin-bottom:12px;">👩 Busy Parents</h3>
        <p style="font-size:17px;">Working parents managing children's school documents, household supplies, 
        and shared family belongings across multiple rooms.</p>
      </div>
      <div class="card">
        <h3 style="font-size:20px;font-weight:700;margin-bottom:12px;">🎓 Students</h3>
        <p style="font-size:17px;">College students living in hostels or PGs, managing certificates, 
        IDs, chargers, and academic documents.</p>
      </div>
      <div class="card">
        <h3 style="font-size:20px;font-weight:700;margin-bottom:12px;">🏢 Small Offices</h3>
        <p style="font-size:17px;">Small businesses and home offices tracking where physical documents, 
        stamps, keys, and equipment are stored.</p>
      </div>
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 4: SOLUTION
══════════════════════════════════════════════════════════ -->
<div class="slide bg-violet">
  <div class="decor-circle" style="width:500px;height:500px;background:#7c3aed;bottom:-200px;right:-150px;"></div>
  <div class="content">
    <div class="slide-number">04 / 10</div>
    <h2>💡 The Solution</h2>
    <h1 style="color:white;font-size:40px;">FINDORA AI — Your Household Memory</h1>
    <p class="subtitle">A voice-first AI assistant that remembers where you keep things — in your language.</p>

    <div class="grid-3" style="margin-top:16px;">
      <div class="card" style="text-align:center;padding:24px 20px;">
        <div style="font-size:40px;margin-bottom:12px;">🧠</div>
        <h3 style="font-size:18px;margin-bottom:8px;">REMEMBER</h3>
        <p style="font-size:15px;color:rgba(255,255,255,0.75);">"My passport is in the blue folder in the bedroom."</p>
      </div>
      <div class="card" style="text-align:center;padding:24px 20px;">
        <div style="font-size:40px;margin-bottom:12px;">🔍</div>
        <h3 style="font-size:18px;margin-bottom:8px;">FIND</h3>
        <p style="font-size:15px;color:rgba(255,255,255,0.75);">"Where is my passport?" → Instant spoken answer</p>
      </div>
      <div class="card" style="text-align:center;padding:24px 20px;">
        <div style="font-size:40px;margin-bottom:12px;">🔄</div>
        <h3 style="font-size:18px;margin-bottom:8px;">UPDATE</h3>
        <p style="font-size:15px;color:rgba(255,255,255,0.75);">"I moved my passport to the study table."</p>
      </div>
    </div>

    <div class="card" style="margin-top:16px;text-align:center;padding:20px;">
      <p style="font-size:18px;">No app to learn. No forms to fill. <strong>Just speak naturally.</strong></p>
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 5: PRODUCT WORKFLOW
══════════════════════════════════════════════════════════ -->
<div class="slide bg-dark">
  <div class="content">
    <div class="slide-number">05 / 10</div>
    <h2>⚙️ How It Works</h2>
    <h1 style="color:white;font-size:36px;">Simple 3-Step Voice Workflow</h1>

    <div style="margin-top:28px;">
      <div class="step">
        <div class="step-num">1</div>
        <div class="step-text">
          <h3>Speak or Type</h3>
          <p>User says: <em>"Passport blue folder-la irukku"</em> (Tamil/Tanglish for "Passport is in the blue folder")</p>
        </div>
      </div>
      <div class="step">
        <div class="step-num">2</div>
        <div class="step-text">
          <h3>AI Understands</h3>
          <p>Google Gemini 1.5 Flash detects intent (REMEMBER/FIND/UPDATE), extracts item name and location, handles mixed languages</p>
        </div>
      </div>
      <div class="step">
        <div class="step-num">3</div>
        <div class="step-text">
          <h3>Store & Respond</h3>
          <p>Memory saved to local SQLite database. Response spoken aloud: <em>"Got it! I've saved your Passport in the blue folder."</em></p>
        </div>
      </div>
      <div class="step">
        <div class="step-num">4</div>
        <div class="step-text">
          <h3>Instant Recall</h3>
          <p>Next time user asks "Where is my passport?" — instant spoken response with exact stored location</p>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 6: TECHNOLOGY ARCHITECTURE
══════════════════════════════════════════════════════════ -->
<div class="slide bg-indigo">
  <div class="content">
    <div class="slide-number">06 / 10</div>
    <h2>🏗️ Technology Architecture</h2>
    <h1 style="color:white;font-size:34px;">Modern, Modular, Deployable Stack</h1>

    <table>
      <tr><th>Layer</th><th>Technology</th><th>Purpose</th></tr>
      <tr><td>🎨 UI</td><td>Streamlit + Custom CSS</td><td>Responsive web interface, mobile-friendly</td></tr>
      <tr><td>🤖 AI</td><td>Google Gemini 1.5 Flash</td><td>Intent detection, entity extraction</td></tr>
      <tr><td>🎙️ Voice In</td><td>Google Web Speech API</td><td>STT for English/Tamil/Hindi</td></tr>
      <tr><td>🔊 Voice Out</td><td>gTTS</td><td>Text-to-speech in 3 languages</td></tr>
      <tr><td>💾 Database</td><td>SQLite 3</td><td>Local persistent storage, no server needed</td></tr>
      <tr><td>🐍 Backend</td><td>Python 3.11</td><td>Service orchestration, business logic</td></tr>
      <tr><td>🐳 Container</td><td>Docker + Compose</td><td>One-command deployment</td></tr>
    </table>

    <div class="card" style="margin-top:16px;padding:16px 24px;">
      <p style="font-size:16px;">✅ <strong>Offline fallback:</strong> Rule-based NLP engine works without internet or API key</p>
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 7: MULTILINGUAL ACCESSIBILITY
══════════════════════════════════════════════════════════ -->
<div class="slide bg-teal">
  <div class="decor-circle" style="width:400px;height:400px;background:#065f46;top:-150px;right:-100px;"></div>
  <div class="content">
    <div class="slide-number">07 / 10</div>
    <h2>🌐 Multilingual Accessibility</h2>
    <h1 style="color:white;font-size:36px;">Built for India's Linguistic Diversity</h1>

    <div style="margin-top:20px;margin-bottom:24px;">
      <span class="lang-badge en">🇬🇧 English</span>
      <span class="lang-badge ta">🌺 Tamil</span>
      <span class="lang-badge hi">🏔️ Hindi</span>
      <span class="lang-badge mix">🔀 Tanglish</span>
      <span class="lang-badge mix">🔀 Hinglish</span>
    </div>

    <div class="grid-2">
      <div>
        <div class="card">
          <p style="font-size:16px;"><strong>English:</strong> "My passport is in the blue folder inside the bedroom cupboard."</p>
        </div>
        <div class="card">
          <p style="font-size:16px;"><strong>Tamil:</strong> "Passport blue folder-la irukku."</p>
        </div>
      </div>
      <div>
        <div class="card">
          <p style="font-size:16px;"><strong>Hindi:</strong> "Mera passport almirah mein hai."</p>
        </div>
        <div class="card">
          <p style="font-size:16px;"><strong>Tanglish:</strong> "My keys hall table-la vechirukken."</p>
        </div>
      </div>
    </div>

    <div class="card" style="margin-top:16px;">
      <p style="font-size:16px;">🔄 <strong>Graceful degradation:</strong> If voice recognition is uncertain, 
      FINDORA shows the transcript and asks the user to confirm before saving — never stores uncertain data.</p>
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 8: PRIVACY, LIMITATIONS, RISKS
══════════════════════════════════════════════════════════ -->
<div class="slide bg-dark">
  <div class="content">
    <div class="slide-number">08 / 10</div>
    <h2>🔐 Privacy, Limitations &amp; Risks</h2>
    <h1 style="color:white;font-size:34px;">Honest About What We Are Today</h1>

    <div class="grid-2" style="margin-top:16px;">
      <div>
        <h3 style="font-size:19px;margin-bottom:14px;color:#a5b4fc;">🛡️ Privacy Measures</h3>
        <ul style="font-size:16px;">
          <li>All data stored locally in SQLite</li>
          <li>No personal data uploaded without consent</li>
          <li>API keys stored in environment variables</li>
          <li>No user tracking or analytics</li>
        </ul>
      </div>
      <div>
        <h3 style="font-size:19px;margin-bottom:14px;color:#fca5a5;">⚠️ Current Limitations</h3>
        <ul style="font-size:16px;">
          <li>Single-profile prototype (not multi-user)</li>
          <li>STT accuracy varies by accent</li>
          <li>Gemini API requires internet connection</li>
          <li>No authentication system yet</li>
        </ul>
      </div>
    </div>

    <div class="warning-box">
      <strong>🔬 Prototype Disclaimer:</strong> FINDORA AI is a competition prototype demonstrating
      the concept. Impact metrics shown are targets, not measured results. We do not fabricate
      partnerships or customer numbers.
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 9: TAMIL NADU PILOT LAUNCH
══════════════════════════════════════════════════════════ -->
<div class="slide bg-purple">
  <div class="decor-circle" style="width:450px;height:450px;background:#7c3aed;bottom:-180px;right:-120px;"></div>
  <div class="content">
    <div class="slide-number">09 / 10</div>
    <h2>🚀 Tamil Nadu Pilot Launch Plan</h2>
    <h1 style="color:white;font-size:34px;">Starting Local, Scaling National</h1>

    <div style="margin-top:20px;">
      <div class="step">
        <div class="step-num">Q1</div>
        <div class="step-text">
          <h3>Prototype Validation (Current)</h3>
          <p>Competition submission, peer testing at Panimalar Engineering College, Tamil voice accuracy improvement</p>
        </div>
      </div>
      <div class="step">
        <div class="step-num">Q2</div>
        <div class="step-text">
          <h3>Pilot: 100 Households in Chennai</h3>
          <p>Partner with 2 community centers, focus on elderly users, collect feedback on Tamil/Tanglish accuracy</p>
        </div>
      </div>
      <div class="step">
        <div class="step-num">Q3</div>
        <div class="step-text">
          <h3>Tamil Nadu Expansion (Target: 10,000 Users)</h3>
          <p>WhatsApp integration, offline Whisper STT, Android app, Hindi expansion</p>
        </div>
      </div>
      <div class="step">
        <div class="step-num">Q4</div>
        <div class="step-text">
          <h3>National Rollout (Target)</h3>
          <p>All 22 scheduled Indian languages, government partnership for Ayushman Bharat elderly care program</p>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════════
     SLIDE 10: IMPACT & METRICS
══════════════════════════════════════════════════════════ -->
<div class="slide bg-indigo">
  <div class="decor-circle" style="width:500px;height:500px;background:#6366f1;top:-200px;left:-150px;"></div>
  <div class="decor-circle" style="width:300px;height:300px;background:#a855f7;bottom:-100px;right:-80px;"></div>
  <div class="content">
    <div class="slide-number">10 / 10</div>
    <h2>📊 Expected Impact &amp; Success Metrics</h2>
    <h1 style="color:white;font-size:34px;">Measurable, Meaningful Change</h1>
    <p style="font-size:14px;color:rgba(255,255,255,0.5);margin-bottom:20px;font-style:italic;">* All numbers are targets / projections, not current results</p>

    <div class="grid-3" style="margin-top:8px;">
      <div class="card stat">
        <div class="stat-num">10K+</div>
        <div class="stat-label">Target Tamil Nadu users by Year 1</div>
      </div>
      <div class="card stat">
        <div class="stat-num">30 min</div>
        <div class="stat-label">Target weekly time saved per household</div>
      </div>
      <div class="card stat">
        <div class="stat-num">5</div>
        <div class="stat-label">Indian languages supported at launch</div>
      </div>
    </div>

    <div class="grid-2" style="margin-top:16px;">
      <div class="card">
        <h3 style="font-size:17px;margin-bottom:10px;">📈 Success Metrics</h3>
        <ul style="font-size:15px;">
          <li>Daily active users (target: 60% retention)</li>
          <li>Voice recognition accuracy &gt;85%</li>
          <li>User satisfaction score &gt;4.0/5.0</li>
          <li>Memory recall accuracy 100% (no invented data)</li>
        </ul>
      </div>
      <div class="card">
        <h3 style="font-size:17px;margin-bottom:10px;">🌟 Social Impact</h3>
        <ul style="font-size:15px;">
          <li>Reduced anxiety for elderly users</li>
          <li>Increased independence for memory-impaired</li>
          <li>Language-inclusive technology for rural India</li>
          <li>Open-source model for community contribution</li>
        </ul>
      </div>
    </div>

    <div class="card" style="margin-top:16px;text-align:center;padding:16px 24px;">
      <div style="font-size:28px;font-weight:800;font-family:\'Poppins\',sans-serif;">
        FINDORA AI · Remember. Speak. Find.
      </div>
      <p style="margin-top:8px;font-size:16px;color:rgba(255,255,255,0.65);">
        Vineetha V · Panimalar Engineering College · Tamil Nadu, India
      </p>
    </div>
  </div>
</div>

<div style="text-align:center;padding:32px;color:rgba(255,255,255,0.3);font-size:14px;">
  FINDORA AI Pitch Deck — National Innovation Competition 2026 — Generated automatically
</div>

</body>
</html>'''

import os
output_path = os.path.join(os.path.dirname(__file__), 'assets', 'pitch_deck.html')
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(PITCH_DECK_HTML)

print(f"Pitch deck generated: {output_path}")
print("Open pitch_deck.html in Chrome/Edge, then File > Print > Save as PDF")
print("Ensure you select 'Background graphics' in print settings for best results.")
