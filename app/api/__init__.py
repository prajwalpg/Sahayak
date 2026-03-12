"""
API routes module
"""

from fastapi import APIRouter

from .content import router as content_router
from .multimodal import router as multimodal_router
from .knowledge import router as knowledge_router
from .visual import router as visual_router
from .audio import router as audio_router
from .games import router as games_router
from .lessons import router as lessons_router

# Create main API router
router = APIRouter()

# Include sub-routers
router.include_router(content_router, prefix="/content", tags=["content"])
router.include_router(multimodal_router, prefix="/multimodal", tags=["multimodal"])
router.include_router(knowledge_router, prefix="/knowledge", tags=["knowledge"])
router.include_router(visual_router, prefix="/visual", tags=["visual"])
router.include_router(audio_router, prefix="/audio", tags=["audio"])
router.include_router(games_router, prefix="/games", tags=["games"])
router.include_router(lessons_router, prefix="/lessons", tags=["lessons"])
