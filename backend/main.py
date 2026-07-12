"""
FastAPI application entrypoint for the AI-First CRM HCP Module.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from backend.database import init_db
from backend.routers.interactions import router as interactions_router
from backend.routers.chat import router as chat_router

app = FastAPI(
    title="AI-First CRM – HCP Module",
    description="Log HCP interactions via structured form or conversational AI chat.",
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
origins_env = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
origins = [o.strip() for o in origins_env.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup ───────────────────────────────────────────────────────────────────
@app.on_event("startup")
def on_startup():
    """Initialize the SQLite database and seed HCP data."""
    init_db()
    print("✅ Database initialized")


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(interactions_router)
app.include_router(chat_router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "AI-First CRM HCP Module"}
