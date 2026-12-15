# AI Cybersecurity Incident Response Lab

Multi-agent cybersecurity incident analysis platform built with FastAPI and React + Vite.

## Architecture

- **Analyzer (`backend/agents/analyzer.py`)**: Classifies incoming security incidents by type, severity, and confidence (via OpenAI when configured, with deterministic keyword fallback and invalid-input detection).
- **Researcher (`backend/agents/researcher.py`)**: Maps incident types to MITRE ATT&CK technique IDs (`backend/tools/mitre_lookup.py`) and extracts Indicators of Compromise (`backend/tools/ioc_extractor.py`).
- **Planner (`backend/agents/planner.py`)**: Generates actionable incident response steps (including IOC containment) and revises them based on Verifier feedback.
- **Verifier (`backend/agents/verifier.py`)**: Reviews response plans and drives the revision loop (up to `MAX_ITERATIONS = 3` in `backend/orchestrator.py`).
- **Frontend (`ai-cyber-lab-frontend/`)**: React dashboard with Incident Analyzer, Security Testing Center, Workflow Timeline, and System Metrics views.

## Running Locally

### 1. Backend (FastAPI)

```powershell
cd backend
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload
```

Optional environment variables in `backend/.env` (see `backend/.env.example`):
- `OPENAI_API_KEY`: Enables OpenAI-backed agent responses (falls back automatically to deterministic rules if unset or unreachable).
- `OPENAI_MODEL`: Defaults to `gpt-4o-mini`.
- `AI_CYBER_LAB_DISABLE_LLM=1`: Forces deterministic offline mode.
- `CORS_ORIGINS`: Comma-separated allowed frontend origins (defaults to `*`).

### 2. Frontend (React + Vite)

```powershell
cd ai-cyber-lab-frontend
npm install
copy .env.example .env
npm run dev
```

Set `VITE_API_URL` in `ai-cyber-lab-frontend/.env` (or in Vercel environment variables) to point to your deployed backend URL (defaults to `http://localhost:8000`).

## Deployment

- **Backend**: Includes `render.yaml`, `backend/Procfile`, and `backend/Dockerfile` for deploying FastAPI on Render or any Docker host.
- **Frontend**: Includes `ai-cyber-lab-frontend/vercel.json` for deploying the Vite build on Vercel.

## Testing & Verification

```powershell
# Backend tests
cd backend
python -m pytest -v

# Frontend lint & build
cd ai-cyber-lab-frontend
npm run lint
npm run build
```
"# Final-Tech-3500" 
