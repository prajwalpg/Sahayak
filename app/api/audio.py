"""
Audio processing API endpoints
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
from app.services.audio_service import AudioService

router = APIRouter()

# Initialize audio service
audio_service = AudioService()


class AudioAssessmentRequest(BaseModel):
    """Audio assessment request model"""
    text: str
    language: str = "en"
    grade_level: Optional[int] = None
    assessment_type: str = "reading"  # reading, pronunciation, comprehension


class AudioAssessmentResponse(BaseModel):
    """Audio assessment response model"""
    score: float
    feedback: str
    areas_for_improvement: List[str]
    pronunciation_accuracy: Optional[float] = None
    fluency_score: Optional[float] = None
    suggestions: List[str]


class TextToSpeechRequest(BaseModel):
    """Text to speech request model"""
    text: str
    language: str = "en"
    voice_speed: str = "normal"  # slow, normal, fast
    voice_type: str = "female"  # male, female


@router.post("/assess-reading", response_model=AudioAssessmentResponse)
async def assess_reading(
    text: str = Form(...),
    language: str = Form("en"),
    grade_level: Optional[int] = Form(None),
    assessment_type: str = Form("reading"),
    audio_file: UploadFile = File(...)
):
    """
    Assess student reading from audio recording

    Analyzes pronunciation, fluency, and comprehension from audio input
    """
    try:
        # Validate file type
        if not audio_file.content_type.startswith("audio/"):
            raise HTTPException(status_code=400, detail="File must be an audio file")

        # Read audio file
        audio_data = await audio_file.read()

        if len(audio_data) == 0:
            raise HTTPException(status_code=400, detail="Empty audio file")

        # Assess reading using audio service
        assessment_result = await audio_service.assess_reading(
            audio_data=audio_data,
            expected_text=text,
            language=language,
            grade_level=grade_level
        )

        if assessment_result["status"] == "error":
            raise HTTPException(status_code=500, detail=assessment_result["message"])

        return AudioAssessmentResponse(
            score=assessment_result["overall_score"],
            feedback=assessment_result["feedback"],
            areas_for_improvement=assessment_result["areas_for_improvement"],
            pronunciation_accuracy=assessment_result["pronunciation_accuracy"],
            fluency_score=assessment_result["fluency_score"],
            suggestions=assessment_result["suggestions"]
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reading assessment failed: {str(e)}")


@router.post("/text-to-speech")
async def convert_text_to_speech(request: TextToSpeechRequest):
    """
    Convert text to speech in local language

    Generates audio files for pronunciation practice and content delivery
    """
    try:
        # Generate speech using audio service
        tts_result = await audio_service.text_to_speech(
            text=request.text,
            language=request.language,
            voice_speed=request.voice_speed,
            voice_type=request.voice_type
        )

        if tts_result["status"] == "error":
            raise HTTPException(status_code=500, detail=tts_result["message"])

        return {
            "status": tts_result["status"],
            "audio_url": tts_result["audio_url"],
            "duration": tts_result["duration"],
            "language": request.language,
            "voice_type": request.voice_type,
            "file_size": tts_result.get("file_size", 0)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text-to-speech conversion failed: {str(e)}")


@router.get("/supported-voices")
async def get_supported_voices():
    """Get available voice options for text-to-speech"""
    return audio_service.get_supported_voices()
