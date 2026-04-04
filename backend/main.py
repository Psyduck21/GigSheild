"""
ClaimPulse FastAPI Application Entry Point.
"""

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import create_tables
from routes import auth, policy, premium, claims, admin
from services.trigger_monitor import trigger_monitor_loop


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup and shutdown tasks."""
    # Create all DB tables
    create_tables()
    print("[ClaimPulse] Database tables ready.")

    # Start the trigger monitoring loop as a background task
    monitor_task = asyncio.create_task(trigger_monitor_loop())
    print("[ClaimPulse] Trigger monitor started.")

    yield

    # Cleanup on shutdown
    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass
    print("[ClaimPulse] Shutdown complete.")


app = FastAPI(
    title="ClaimPulse API",
    description="Parametric income insurance for India's gig delivery workers.",
    version="2.0.0",
    lifespan=lifespan
)

# Allow React frontend (Vite default: port 5173) to talk to the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all route modules
app.include_router(auth.router)
app.include_router(policy.router)
app.include_router(premium.router)
app.include_router(claims.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {
        "service": "ClaimPulse API",
        "version": "2.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
