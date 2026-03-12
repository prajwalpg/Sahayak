"""
Knowledge base API endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.services.ai_service import AIService
from app.services.language_service import LanguageService

router = APIRouter()

# Initialize services
ai_service = AIService()
language_service = LanguageService()


class QuestionRequest(BaseModel):
    """Question request model"""
    question: str
    language: str = "en"
    grade_level: Optional[int] = None
    subject: Optional[str] = None
    include_analogies: bool = True


class AnswerResponse(BaseModel):
    """Answer response model"""
    answer: str
    analogies: list = []
    language: str
    difficulty_level: str
    related_topics: list = []
    visual_aids_suggested: list = []


@router.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Get simple, accurate explanations for student questions

    Provides age-appropriate answers with analogies in local language
    """
    try:
        # Validate language support
        if not language_service.is_supported_language(request.language):
            raise HTTPException(
                status_code=400,
                detail=f"Language '{request.language}' is not supported"
            )

        # Get regional context for analogies
        regional_context = language_service.get_regional_context(request.language)

        # Build knowledge base prompt
        knowledge_prompt = _build_knowledge_prompt(
            request.question,
            request.language,
            request.grade_level,
            request.subject,
            request.include_analogies,
            regional_context
        )

        # Generate answer using AI service
        answer_result = await ai_service.generate_content(
            prompt=knowledge_prompt,
            language=request.language,
            grade_levels=[request.grade_level] if request.grade_level else [5],
            subject=request.subject,
            content_type="explanation"
        )

        # Parse the response to extract structured information
        parsed_answer = _parse_knowledge_response(answer_result["content"])

        return AnswerResponse(
            answer=parsed_answer.get("main_answer", answer_result["content"]),
            analogies=parsed_answer.get("analogies", []),
            language=request.language,
            difficulty_level=_determine_difficulty_level(request.grade_level),
            related_topics=parsed_answer.get("related_topics", []),
            visual_aids_suggested=parsed_answer.get("visual_aids", [])
        )

    except HTTPException:
        raise
    except Exception as e:
        # Provide fallback answer
        fallback_answer = _get_fallback_answer(request.question, request.language)
        return AnswerResponse(**fallback_answer)


@router.get("/topics/{subject}")
async def get_subject_topics(subject: str, grade_level: Optional[int] = None):
    """Get available topics for a subject"""
    try:
        topics_db = _get_subject_topics_database()
        subject_topics = topics_db.get(subject.lower(), {})

        if grade_level:
            # Filter topics by grade level
            filtered_topics = {
                topic: details for topic, details in subject_topics.items()
                if grade_level in details.get("grade_levels", [])
            }
            subject_topics = filtered_topics

        return {
            "subject": subject,
            "grade_level": grade_level,
            "topics": list(subject_topics.keys()),
            "subtopics": subject_topics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _build_knowledge_prompt(
    question: str,
    language: str,
    grade_level: Optional[int],
    subject: Optional[str],
    include_analogies: bool,
    regional_context: dict
) -> str:
    """Build prompt for knowledge base question answering"""

    grade_text = f"Grade {grade_level}" if grade_level else "Primary school"

    # Get cultural examples for analogies
    cultural_examples = []
    if regional_context:
        cultural_examples = [
            f"Festivals: {', '.join(regional_context.get('festivals', [])[:2])}",
            f"Foods: {', '.join(regional_context.get('foods', [])[:2])}",
            f"Animals: {', '.join(regional_context.get('animals', [])[:2])}"
        ]

    prompt = f"""
You are an expert teacher explaining concepts to {grade_text} students in India.

QUESTION: {question}
LANGUAGE: {language}
SUBJECT: {subject or 'General'}
GRADE LEVEL: {grade_text}

CULTURAL CONTEXT:
{chr(10).join(cultural_examples) if cultural_examples else 'Use Indian cultural references'}

INSTRUCTIONS:
1. Provide a clear, simple explanation appropriate for the grade level
2. Use age-appropriate vocabulary and concepts
3. {"Include 2-3 analogies using familiar Indian examples" if include_analogies else "Focus on direct explanation"}
4. Make it relatable to Indian students' daily life
5. Include practical examples they can understand
6. Keep the explanation engaging and easy to remember

FORMAT YOUR RESPONSE AS:
MAIN_ANSWER: [Your clear explanation here]
{"ANALOGIES: [List 2-3 analogies separated by semicolons]" if include_analogies else ""}
RELATED_TOPICS: [List 2-3 related topics separated by semicolons]
VISUAL_AIDS: [Suggest 1-2 visual aids that would help explain this concept]

Make sure the explanation is accurate, age-appropriate, and culturally relevant for Indian students.
"""

    return prompt.strip()


def _parse_knowledge_response(response_text: str) -> dict:
    """Parse structured knowledge response"""
    parsed = {}

    try:
        lines = response_text.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith('MAIN_ANSWER:'):
                parsed['main_answer'] = line.replace('MAIN_ANSWER:', '').strip()
            elif line.startswith('ANALOGIES:'):
                analogies_text = line.replace('ANALOGIES:', '').strip()
                parsed['analogies'] = [a.strip() for a in analogies_text.split(';') if a.strip()]
            elif line.startswith('RELATED_TOPICS:'):
                topics_text = line.replace('RELATED_TOPICS:', '').strip()
                parsed['related_topics'] = [t.strip() for t in topics_text.split(';') if t.strip()]
            elif line.startswith('VISUAL_AIDS:'):
                aids_text = line.replace('VISUAL_AIDS:', '').strip()
                parsed['visual_aids'] = [v.strip() for v in aids_text.split(';') if v.strip()]

    except Exception as e:
        # If parsing fails, use the whole response as main answer
        parsed['main_answer'] = response_text

    # Set defaults
    parsed.setdefault('main_answer', response_text)
    parsed.setdefault('analogies', [])
    parsed.setdefault('related_topics', [])
    parsed.setdefault('visual_aids', [])

    return parsed


def _determine_difficulty_level(grade_level: Optional[int]) -> str:
    """Determine difficulty level based on grade"""
    if not grade_level:
        return "beginner"

    if grade_level <= 3:
        return "beginner"
    elif grade_level <= 6:
        return "intermediate"
    else:
        return "advanced"


def _get_fallback_answer(question: str, language: str) -> dict:
    """Provide fallback answer when AI generation fails"""

    fallback_answers = {
        "en": {
            "answer": "This is an interesting question! Let me explain it in simple terms. Every question has an answer, and learning helps us understand the world around us. I encourage you to explore this topic further with your teacher.",
            "analogies": ["Learning is like building blocks - each new fact helps build your knowledge", "Questions are like keys that unlock new understanding"],
            "related_topics": ["Basic concepts", "Further exploration"],
            "visual_aids": ["Simple diagram", "Chart or illustration"]
        },
        "hi": {
            "answer": "यह एक दिलचस्प सवाल है! मैं इसे आसान शब्दों में समझाता हूं। हर सवाल का जवाब होता है, और सीखना हमें अपने आसपास की दुनिया को समझने में मदद करता है।",
            "analogies": ["सीखना ईंटों की तरह है - हर नई बात हमारे ज्ञान को बढ़ाती है"],
            "related_topics": ["बुनियादी बातें", "और जानकारी"],
            "visual_aids": ["सरल चित्र", "चार्ट या तस्वीर"]
        }
    }

    lang_answer = fallback_answers.get(language, fallback_answers["en"])

    return {
        "answer": lang_answer["answer"],
        "analogies": lang_answer["analogies"],
        "language": language,
        "difficulty_level": "beginner",
        "related_topics": lang_answer["related_topics"],
        "visual_aids_suggested": lang_answer["visual_aids"]
    }


def _get_subject_topics_database() -> dict:
    """Get database of topics organized by subject"""
    return {
        "science": {
            "water_cycle": {
                "grade_levels": [3, 4, 5],
                "concepts": ["evaporation", "condensation", "precipitation"],
                "analogies": ["water cycle is like nature's recycling system"]
            },
            "plants": {
                "grade_levels": [1, 2, 3, 4],
                "concepts": ["roots", "stem", "leaves", "photosynthesis"],
                "analogies": ["plants are like nature's food factories"]
            },
            "solar_system": {
                "grade_levels": [4, 5, 6, 7],
                "concepts": ["sun", "planets", "moon", "stars"],
                "analogies": ["solar system is like a cosmic family"]
            }
        },
        "mathematics": {
            "addition": {
                "grade_levels": [1, 2, 3],
                "concepts": ["counting", "sum", "plus"],
                "analogies": ["addition is like collecting things together"]
            },
            "fractions": {
                "grade_levels": [3, 4, 5],
                "concepts": ["parts", "whole", "numerator", "denominator"],
                "analogies": ["fractions are like pieces of a roti"]
            },
            "geometry": {
                "grade_levels": [4, 5, 6],
                "concepts": ["shapes", "angles", "area", "perimeter"],
                "analogies": ["geometry is like understanding the shapes around us"]
            }
        },
        "social_studies": {
            "indian_history": {
                "grade_levels": [4, 5, 6, 7],
                "concepts": ["ancient india", "freedom struggle", "culture"],
                "analogies": ["history is like stories of our ancestors"]
            },
            "geography": {
                "grade_levels": [3, 4, 5, 6],
                "concepts": ["rivers", "mountains", "states", "climate"],
                "analogies": ["geography is like reading nature's map"]
            }
        }
    }
