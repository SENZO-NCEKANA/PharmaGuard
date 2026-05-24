"""
API v1 router that includes all endpoint routers.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import products, analysis, agent, monitoring, documents

# Create main API router
api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    products.router,
    prefix="/products",
    tags=["products"]
)

# Include analysis router for OpenAI-powered pharmaceutical analysis
api_router.include_router(
    analysis.router,
    prefix="/analysis",
    tags=["analysis"]
)

api_router.include_router(
    agent.router,
    prefix="/agent",
    tags=["agent"]
)

api_router.include_router(
    monitoring.router,
    prefix="/monitoring",
    tags=["monitoring"]
)

api_router.include_router(
    documents.router,
    prefix="/documents",
    tags=["documents"]
)

# Add more routers as they are implemented
# api_router.include_router(
#     name_analysis.router,
#     prefix="/analyze-name",
#     tags=["analysis"]
# )
# api_router.include_router(
#     packaging_analysis.router,
#     prefix="/analyze-packaging",
#     tags=["analysis"]
# )
# api_router.include_router(
#     surveillance.router,
#     prefix="/surveillance",
#     tags=["surveillance"]
# )

# Made with Bob
