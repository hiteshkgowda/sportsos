"""
Root API router.

All bounded-context routers are registered here and mounted under
the /api/v1 prefix in main.py.

Prefix convention:
  /api/v1/auth          → identity context (authentication flows)
  /api/v1/users         → identity context (user profiles)
  /api/v1/communities   → community context
  /api/v1/events        → activity context
  /api/v1/tournaments   → competition context
  /api/v1/venues        → venue context
  /api/v1/officials     → officiating context
  /api/v1/payments      → payments context
  /api/v1/messages      → communication context
  /api/v1/notifications → notifications context
  /api/v1/discovery     → discovery context
  /api/v1/reputation    → reputation context
  /api/v1/analytics     → analytics context
  /api/v1/eos           → eos context (AI)
  /api/v1/admin         → administration context

Routers are added here as bounded contexts are implemented in later milestones.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.interfaces.http.health import router as health_router

# Root router — mounted at settings.api_prefix in main.py
api_router = APIRouter()

# Infrastructure
api_router.include_router(health_router)

# ---------------------------------------------------------------------------
# Bounded context routers — added per milestone.
# ---------------------------------------------------------------------------
# from app.interfaces.http.identity.router import router as identity_router
# api_router.include_router(identity_router, prefix="/auth")
# ... etc.
