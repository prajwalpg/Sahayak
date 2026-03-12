"""
Content generation API endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.ai_service import AIService
from app.services.language_service import LanguageService

router = APIRouter()

# Initialize services
ai_service = AIService()
language_service = LanguageService()


class ContentRequest(BaseModel):
    """Content generation request model"""
    prompt: str
    language: str = "en"
    grade_levels: List[int] = [1, 2, 3, 4, 5]
    subject: Optional[str] = None
    cultural_context: Optional[str] = None
    content_type: str = "story"  # story, explanation, worksheet, etc.


class ContentResponse(BaseModel):
    """Content generation response model"""
    content: str
    language: str
    grade_level: int
    subject: Optional[str] = None
    metadata: dict = {}


@router.post("/generate", response_model=ContentResponse)
async def generate_content(request: ContentRequest):
    """
    Generate hyper-local educational content

    This endpoint generates culturally relevant educational content
    in the specified local language for multi-grade classrooms.
    """
    try:
        # Validate language support
        if not language_service.is_supported_language(request.language):
            raise HTTPException(
                status_code=400,
                detail=f"Language '{request.language}' is not supported"
            )

        # Get regional context for the language
        regional_context = language_service.get_regional_context(request.language)

        # Generate content using AI service
        result = await ai_service.generate_content(
            prompt=request.prompt,
            language=request.language,
            grade_levels=request.grade_levels,
            subject=request.subject,
            cultural_context=request.cultural_context,
            content_type=request.content_type
        )

        return ContentResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return {
        "languages": language_service.get_supported_languages()
    }


@router.get("/regional-context/{language_code}")
async def get_regional_context(language_code: str):
    """Get regional context for a specific language"""
    if not language_service.is_supported_language(language_code):
        raise HTTPException(
            status_code=400,
            detail=f"Language '{language_code}' is not supported"
        )

    context = language_service.get_regional_context(language_code)
    return {
        "language": language_code,
        "language_name": language_service.get_language_name(language_code),
        "context": context
    }
