"""
Multimodal processing API endpoints
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from pydantic import BaseModel
from typing import List, Optional
from app.services.ai_service import AIService

router = APIRouter()

# Initialize AI service
ai_service = AIService()


class WorksheetRequest(BaseModel):
    """Worksheet generation request model"""
    grade_levels: List[int]
    language: str = "en"
    difficulty_levels: List[str] = ["easy", "medium", "hard"]
    subject: Optional[str] = None


class WorksheetResponse(BaseModel):
    """Worksheet generation response model"""
    worksheets: List[dict]
    original_content: str
    metadata: dict


@router.post("/analyze-textbook", response_model=dict)
async def analyze_textbook_page(file: UploadFile = File(...)):
    """
    Analyze uploaded textbook page image

    Uses multimodal AI to extract content and structure from textbook pages
    """
    try:
        # Validate file type
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        # Validate file size (max 10MB)
        file_size = 0
        content = await file.read()
        file_size = len(content)

        if file_size > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(status_code=400, detail="File size too large. Maximum 10MB allowed.")

        if file_size == 0:
            raise HTTPException(status_code=400, detail="Empty file uploaded.")

        # Analyze image using AI service
        analysis_result = await ai_service.analyze_image(content)

        return analysis_result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")


@router.post("/generate-worksheets", response_model=WorksheetResponse)
async def generate_differentiated_worksheets(
    file: UploadFile = File(...),
    grade_levels: List[int] = Form(...),
    language: str = Form("en"),
    difficulty_levels: List[str] = Form(["easy", "medium", "hard"]),
    subject: Optional[str] = Form(None)
):
    """
    Generate differentiated worksheets from textbook page

    Creates multiple versions of worksheets tailored to different grade levels
    """
    try:
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        # Read and analyze the image first
        content = await file.read()
        analysis_result = await ai_service.analyze_image(content)

        if analysis_result["status"] != "success":
            raise HTTPException(status_code=400, detail="Failed to analyze the uploaded image")

        # Normalize form values (grade_levels and difficulty_levels arrive as comma-separated strings in many clients)
        def _normalize_list(value):
            if isinstance(value, list):
                return value
            if isinstance(value, str):
                return [v.strip() for v in value.split(',') if v.strip()]
            return []

        grades = [int(g) for g in _normalize_list(grade_levels)]
        diffs = [d for d in _normalize_list(difficulty_levels)]

        # Generate worksheets for each grade level
        worksheets = []
        for grade_level in grades:
            for difficulty in diffs:
                worksheet_content = await _generate_worksheet_content(
                    analysis_result, grade_level, difficulty, language, subject
                )
                worksheets.append(worksheet_content)

        return WorksheetResponse(
            worksheets=worksheets,
            original_content=analysis_result.get("extracted_text", ""),
            metadata={
                "language": language,
                "subject": subject or analysis_result.get("subject_detected", "general"),
                "original_grade_level": analysis_result.get("grade_level_detected", 5),
                "main_topic": analysis_result.get("main_topic", ""),
                "generation_time": __import__("datetime").datetime.utcnow().isoformat() + "Z"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Worksheet generation failed: {str(e)}")


async def _generate_worksheet_content(
    analysis_result: dict,
    grade_level: int,
    difficulty: str,
    language: str,
    subject: Optional[str]
) -> dict:
    """Generate worksheet content for specific grade level and difficulty"""

    # Build prompt for worksheet generation
    main_topic = analysis_result.get("main_topic", "Educational content")
    key_concepts = analysis_result.get("key_concepts", [])
    original_grade = analysis_result.get("grade_level_detected", 5)

    worksheet_prompt = f"""
Create a worksheet for Grade {grade_level} students (difficulty: {difficulty}) based on this content:

TOPIC: {main_topic}
KEY CONCEPTS: {', '.join(key_concepts)}
ORIGINAL GRADE LEVEL: {original_grade}
SUBJECT: {subject or analysis_result.get('subject_detected', 'general')}

Generate a worksheet with:
1. 3-5 questions appropriate for Grade {grade_level}
2. Difficulty level: {difficulty}
3. Mix of question types (multiple choice, short answer, fill-in-the-blank)
4. Clear instructions
5. Answer key

Make it engaging and age-appropriate for Indian students.
"""

    try:
        # Generate worksheet using AI service
        worksheet_result = await ai_service.generate_content(
            prompt=worksheet_prompt,
            language=language,
            grade_levels=[grade_level],
            subject=subject,
            content_type="worksheet"
        )

        return {
            "grade_level": grade_level,
            "difficulty": difficulty,
            "content": worksheet_result["content"],
            "exercises": _extract_exercises_from_content(worksheet_result["content"]),
            "instructions": f"Complete this worksheet designed for Grade {grade_level} ({difficulty} level)",
            "estimated_time": _estimate_completion_time(grade_level, difficulty),
            "learning_objectives": key_concepts[:3]  # Top 3 concepts
        }

    except Exception as e:
        # Fallback worksheet
        return {
            "grade_level": grade_level,
            "difficulty": difficulty,
            "content": f"Worksheet for Grade {grade_level} on {main_topic} (Difficulty: {difficulty})\n\n1. What is the main topic of this lesson?\n2. List two important points you learned.\n3. How can you apply this knowledge in daily life?",
            "exercises": ["Question 1", "Question 2", "Question 3"],
            "instructions": f"Complete this worksheet designed for Grade {grade_level}",
            "estimated_time": "15-20 minutes",
            "learning_objectives": key_concepts[:3],
            "note": f"Fallback worksheet generated due to: {str(e)}"
        }


def _extract_exercises_from_content(content: str) -> List[str]:
    """Extract individual exercises from worksheet content"""
    import re

    # Find numbered questions
    questions = re.findall(r'\d+\.\s*([^0-9]+?)(?=\d+\.|$)', content, re.DOTALL)
    return [q.strip() for q in questions if q.strip()]


def _estimate_completion_time(grade_level: int, difficulty: str) -> str:
    """Estimate time needed to complete worksheet"""
    base_time = {
        "easy": 10,
        "medium": 15,
        "hard": 25
    }

    # Adjust for grade level
    time_minutes = base_time.get(difficulty, 15) + (grade_level - 3) * 2
    time_minutes = max(5, min(time_minutes, 45))  # Between 5-45 minutes

    return f"{time_minutes-5}-{time_minutes+5} minutes"
