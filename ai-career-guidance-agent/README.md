# CareerNexus AI — Multi-Agent Career Guidance & Trajectory Engine

A full-stack, multi-agent **AI Career Guidance System** designed with a sleek glassmorphic dark-mode Command Center UI, real-time agent pipeline orchestration, interactive skill-gap radar visualization, and deterministic fallback mode (works with or without a live `GEMINI_API_KEY`).

## Project Structure

```text
ai-career-guidance-agent/
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── main.py                  # FastAPI REST & SSE server + static frontend host
│       ├── core/
│       │   ├── __init__.py
│       │   └── config.py            # Environment & model fallback configuration
│       ├── models/
│       │   ├── __init__.py
│       │   └── schemas.py           # Pydantic request/response contracts
│       ├── agents/
│       │   ├── __init__.py
│       │   └── pipeline.py          # 4-Agent Orchestrator (Profiler, Market, Architect, Coach)
│       └── services/
│           ├── __init__.py
│           └── fallback_engine.py   # Rich domain-aware offline simulation engine
└── frontend/
    ├── index.html                   # Glassmorphic Command Center UI
    ├── css/
    │   └── styles.css               # Custom dark-nebula theme, animations & responsive grid
    └── js/
        └── app.js                   # Interactive state, Radar Chart, Roadmap & Mock Interviewer
```

## Multi-Agent Architecture

1. **Agent 01 — Profile & Resume Auditor (`PROFILE_AUDITOR`)**: Parses candidate background, current skills, academic/work stage, and target role to compute readiness scores across 6 core dimensions.
2. **Agent 02 — Market & Role Intelligence (`MARKET_SCOUT`)**: Maps live industry demand, compensation bands (INR LPA & Global USD), top hiring archetypes, and high-leverage skill gaps.
3. **Agent 03 — 12-Week Trajectory Architect (`ROADMAP_ARCHITECT`)**: Builds a phased 3-sprint execution plan with capstone deliverables, curated tools, and measurable milestones.
4. **Agent 04 — Executive Interview & Pitch Coach (`INTERVIEW_COACH`)**: Generates tailored technical/behavioral interview drills, resume power bullets, and live interactive mock-interview Q&A.

## Quickstart (Windows PowerShell / macOS / Linux)

### 1. Navigate to Backend & Install Dependencies
```bash
cd backend
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure API Key (Optional)
Copy `.env.example` to `.env` and add your Google Gemini API key:
```bash
copy .env.example .env
```
*(If no API key is set, the system automatically runs in **Smart Simulation Mode** with full multi-agent analytics and interactive interview chat so you can test the entire UI immediately.)*

### 3. Launch the Application
```bash
uvicorn app.main:app --reload --port 8000
```
Open **http://127.0.0.1:8000** in your browser.
