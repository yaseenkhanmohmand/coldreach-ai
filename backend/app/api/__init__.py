from fastapi import APIRouter

from app.api.routes import auth, leads, campaigns, sequence_steps, analytics, tracking

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(leads.router, prefix="/leads", tags=["Leads"])
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["Campaigns"])
api_router.include_router(
    sequence_steps.router,
    prefix="/campaigns/{campaign_id}/steps",
    tags=["Sequence Steps"],
)
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(tracking.router, prefix="/tracking", tags=["Tracking"])
