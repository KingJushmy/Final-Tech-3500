import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from orchestrator import run_workflow
from tools.metrics import get_metrics

load_dotenv()

raw_origins = os.getenv("CORS_ORIGINS", "*").strip()
allowed_origins = (
    ["*"]
    if raw_origins == "*"
    else [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
)

app = FastAPI(
    title="AI Cybersecurity Incident Response Lab"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=allowed_origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class IncidentRequest(BaseModel):
    incident: str


@app.get("/")
def home():
    return {
        "status": "running",
        "project": "AI Cybersecurity Incident Response Lab",
    }


@app.post("/analyze")
def analyze(request: IncidentRequest):
    return run_workflow(request.incident)


@app.get("/metrics")
def metrics():
    return get_metrics()