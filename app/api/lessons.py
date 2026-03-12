"""
Lesson Planning API endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from app.services.lesson_service import LessonPlannerService

router = APIRouter()

# Initialize lesson planner service
lesson_service = LessonPlannerService()


class LessonPlanRequest(BaseModel):
    """Request model for lesson plan generation"""
    subject: str
    topic: str
    grade_levels: List[int]
    duration: int  # in minutes
    language: str = "en"
    teaching_style: str = "interactive"
    resources_available: Optional[List[str]] = None


class WeeklyPlanRequest(BaseModel):
    """Request model for weekly lesson planning"""
    subjects: List[str]
    grade_levels: List[int]
    language: str = "en"
    teaching_style: str = "interactive"
    daily_duration: int = 240  # minutes per day
    resources_available: Optional[List[str]] = None


class LessonPlanResponse(BaseModel):
    """Response model for lesson plans"""
    lesson_id: str
    title: str
    subject: str
    topic: str
    grade_levels: List[int]
    duration: int
    language: str
    learning_objectives: List[str]
    activities: List[Dict[str, Any]]
    assessment_methods: List[Dict[str, Any]]
    required_resources: Dict[str, List[str]]


@router.post("/generate", response_model=Dict[str, Any])
async def generate_lesson_plan(request: LessonPlanRequest):
    """
    Generate a comprehensive lesson plan
    
    Creates detailed lesson plans for multi-grade classrooms with differentiated activities
    """
    try:
        # Validate input
        if not 1 <= min(request.grade_levels) <= 10 or not 1 <= max(request.grade_levels) <= 10:
            raise HTTPException(status_code=400, detail="Grade levels must be between 1 and 10")
        
        if not 15 <= request.duration <= 180:
            raise HTTPException(status_code=400, detail="Duration must be between 15 and 180 minutes")
        
        valid_styles = ["interactive", "traditional", "inquiry_based"]
        if request.teaching_style not in valid_styles:
            raise HTTPException(
                status_code=400, 
                detail=f"Teaching style must be one of: {', '.join(valid_styles)}"
            )
        
        # Generate lesson plan
        lesson_plan = await lesson_service.generate_lesson_plan(
            subject=request.subject,
            topic=request.topic,
            grade_levels=request.grade_levels,
            duration=request.duration,
            language=request.language,
            teaching_style=request.teaching_style,
            resources_available=request.resources_available or []
        )
        
        if lesson_plan.get("status") == "fallback":
            return {
                "status": "partial_success",
                "message": "Lesson plan generated with basic template",
                "lesson_plan": lesson_plan
            }
        
        return {
            "status": "success",
            "message": "Lesson plan generated successfully",
            "lesson_plan": lesson_plan
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lesson plan generation failed: {str(e)}")


@router.post("/weekly-plan", response_model=Dict[str, Any])
async def generate_weekly_plan(request: WeeklyPlanRequest):
    """
    Generate a weekly lesson plan schedule
    
    Creates a complete weekly schedule with lessons for multiple subjects
    """
    try:
        # Validate input
        if not request.subjects:
            raise HTTPException(status_code=400, detail="At least one subject must be specified")
        
        if not 120 <= request.daily_duration <= 480:
            raise HTTPException(status_code=400, detail="Daily duration must be between 2-8 hours")
        
        # Generate weekly plan
        weekly_plan = await _generate_weekly_schedule(
            subjects=request.subjects,
            grade_levels=request.grade_levels,
            language=request.language,
            teaching_style=request.teaching_style,
            daily_duration=request.daily_duration,
            resources_available=request.resources_available or []
        )
        
        return {
            "status": "success",
            "message": "Weekly plan generated successfully",
            "weekly_plan": weekly_plan
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Weekly plan generation failed: {str(e)}")


@router.get("/templates")
async def get_lesson_templates():
    """Get available lesson plan templates"""
    return {
        "teaching_styles": [
            {
                "id": "interactive",
                "name": "Interactive Learning",
                "description": "Student-centered with lots of participation and group activities"
            },
            {
                "id": "traditional",
                "name": "Traditional Teaching",
                "description": "Teacher-led with structured presentation and practice"
            },
            {
                "id": "inquiry_based",
                "name": "Inquiry-Based Learning",
                "description": "Students discover concepts through investigation and questioning"
            }
        ],
        "duration_options": [
            {"minutes": 30, "description": "Short lesson"},
            {"minutes": 45, "description": "Standard lesson"},
            {"minutes": 60, "description": "Extended lesson"},
            {"minutes": 90, "description": "Double period"}
        ],
        "common_subjects": [
            "mathematics", "science", "language", "social_studies", 
            "art", "physical_education", "music"
        ]
    }


@router.get("/curriculum-standards")
async def get_curriculum_standards():
    """Get Indian curriculum standards by subject and grade"""
    return {
        "standards": {
            "mathematics": {
                "grade_1_3": ["Number recognition", "Basic operations", "Shapes", "Patterns"],
                "grade_4_6": ["Fractions", "Decimals", "Geometry", "Data handling"],
                "grade_7_10": ["Algebra", "Advanced geometry", "Statistics", "Probability"]
            },
            "science": {
                "grade_1_3": ["Living/non-living", "Plants and animals", "Weather", "Simple machines"],
                "grade_4_6": ["Life processes", "Materials", "Natural phenomena", "Environment"],
                "grade_7_10": ["Physics concepts", "Chemistry basics", "Biology systems", "Earth science"]
            },
            "language": {
                "grade_1_3": ["Letter recognition", "Basic reading", "Simple writing", "Listening skills"],
                "grade_4_6": ["Reading comprehension", "Grammar", "Creative writing", "Speaking skills"],
                "grade_7_10": ["Literature", "Advanced grammar", "Essay writing", "Communication skills"]
            },
            "social_studies": {
                "grade_1_3": ["Family and community", "Local environment", "Festivals", "Helpers"],
                "grade_4_6": ["Geography basics", "Indian history", "Civics", "Culture"],
                "grade_7_10": ["World geography", "Modern history", "Government", "Economics"]
            }
        }
    }


@router.post("/quick-lesson")
async def generate_quick_lesson(
    subject: str,
    topic: str,
    grade_level: int,
    duration: int = 45,
    language: str = "en"
):
    """
    Generate a quick lesson plan for single grade
    
    Simplified endpoint for generating basic lesson plans quickly
    """
    try:
        request = LessonPlanRequest(
            subject=subject,
            topic=topic,
            grade_levels=[grade_level],
            duration=duration,
            language=language,
            teaching_style="interactive"
        )
        
        return await generate_lesson_plan(request)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quick lesson generation failed: {str(e)}")


@router.get("/resources")
async def get_teaching_resources():
    """Get list of common teaching resources for lesson planning"""
    return {
        "basic_resources": [
            "blackboard", "chalk", "textbooks", "notebooks", "pencils", "eraser"
        ],
        "subject_specific": {
            "mathematics": [
                "ruler", "compass", "protractor", "calculator", "counting materials",
                "geometric shapes", "fraction strips", "number charts"
            ],
            "science": [
                "magnifying glass", "simple lab equipment", "charts", "models",
                "specimens", "measuring tools", "experiment materials"
            ],
            "language": [
                "story books", "picture cards", "flashcards", "audio materials",
                "writing materials", "dictionaries", "newspapers"
            ],
            "social_studies": [
                "maps", "globes", "pictures", "historical artifacts", "charts",
                "local examples", "community resources"
            ]
        },
        "technology": [
            "computer", "projector", "internet", "educational software",
            "tablets", "audio system", "digital content"
        ],
        "alternatives": [
            "Use local materials when possible",
            "Create DIY teaching aids",
            "Encourage student-made materials",
            "Utilize community resources"
        ]
    }


@router.post("/assessment-rubric")
async def generate_assessment_rubric(
    subject: str,
    topic: str,
    grade_levels: List[int],
    assessment_type: str = "formative",
    language: str = "en"
):
    """
    Generate assessment rubric for a lesson
    
    Creates detailed rubrics for evaluating student learning
    """
    try:
        # Generate rubric based on subject and topic
        rubric = {
            "subject": subject,
            "topic": topic,
            "grade_levels": grade_levels,
            "assessment_type": assessment_type,
            "language": language,
            "criteria": _generate_assessment_criteria(subject, topic, grade_levels),
            "performance_levels": [
                {
                    "level": "Excellent (4)",
                    "description": "Exceeds expectations, demonstrates mastery"
                },
                {
                    "level": "Good (3)",
                    "description": "Meets expectations, shows understanding"
                },
                {
                    "level": "Satisfactory (2)",
                    "description": "Approaching expectations, basic understanding"
                },
                {
                    "level": "Needs Improvement (1)",
                    "description": "Below expectations, requires support"
                }
            ],
            "scoring_guide": "Total possible points: 16 (4 criteria × 4 points each)"
        }
        
        return {
            "status": "success",
            "rubric": rubric
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rubric generation failed: {str(e)}")


async def _generate_weekly_schedule(
    subjects: List[str],
    grade_levels: List[int],
    language: str,
    teaching_style: str,
    daily_duration: int,
    resources_available: List[str]
) -> Dict[str, Any]:
    """Generate a weekly lesson schedule"""
    
    # Sample topics for each subject (would be more sophisticated in production)
    sample_topics = {
        "mathematics": ["Addition", "Subtraction", "Shapes", "Patterns", "Numbers"],
        "science": ["Plants", "Animals", "Weather", "Water", "Light"],
        "language": ["Reading", "Writing", "Grammar", "Vocabulary", "Stories"],
        "social_studies": ["Community", "Family", "Festivals", "Geography", "History"]
    }
    
    # Allocate time per subject per day
    time_per_subject = daily_duration // len(subjects)
    
    weekly_schedule = {
        "week_start": datetime.now().strftime("%Y-%m-%d"),
        "grade_levels": grade_levels,
        "language": language,
        "teaching_style": teaching_style,
        "daily_duration": daily_duration,
        "subjects": subjects,
        "schedule": {}
    }
    
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    
    for day in days:
        daily_lessons = []
        
        for i, subject in enumerate(subjects):
            topic = sample_topics.get(subject, ["General Topic"])[i % len(sample_topics.get(subject, ["General Topic"]))]
            
            # Generate lesson for this subject/topic
            lesson_plan = await lesson_service.generate_lesson_plan(
                subject=subject,
                topic=topic,
                grade_levels=grade_levels,
                duration=time_per_subject,
                language=language,
                teaching_style=teaching_style,
                resources_available=resources_available
            )
            
            daily_lessons.append({
                "time_slot": f"{9 + i}:00 - {9 + i + 1}:00",
                "subject": subject,
                "topic": topic,
                "duration": time_per_subject,
                "lesson_summary": lesson_plan.get("lesson_overview", f"Learn about {topic}")
            })
        
        weekly_schedule["schedule"][day] = daily_lessons
    
    return weekly_schedule


def _generate_assessment_criteria(subject: str, topic: str, grade_levels: List[int]) -> List[Dict]:
    """Generate assessment criteria for a subject/topic"""
    
    base_criteria = [
        {
            "criterion": "Understanding of Concepts",
            "description": f"Demonstrates understanding of key {topic} concepts"
        },
        {
            "criterion": "Application of Knowledge",
            "description": f"Applies {topic} knowledge to solve problems or answer questions"
        },
        {
            "criterion": "Communication",
            "description": "Clearly explains thinking and reasoning"
        },
        {
            "criterion": "Participation",
            "description": "Actively engages in lesson activities and discussions"
        }
    ]
    
    # Add subject-specific criteria
    if subject == "mathematics":
        base_criteria.append({
            "criterion": "Problem-Solving Process",
            "description": "Shows clear steps in solving mathematical problems"
        })
    elif subject == "science":
        base_criteria.append({
            "criterion": "Scientific Thinking",
            "description": "Uses observation and reasoning to understand concepts"
        })
    elif subject == "language":
        base_criteria.append({
            "criterion": "Language Skills",
            "description": "Demonstrates appropriate reading, writing, or speaking skills"
        })
    
    return base_criteria[:4]  # Limit to 4 criteria
