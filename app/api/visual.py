"""
Visual aid generation API endpoints
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
from app.services.visual_service import VisualAidService

router = APIRouter()

# Initialize visual service
visual_service = VisualAidService()


class VisualAidRequest(BaseModel):
    """Visual aid generation request model"""
    description: str
    type: str = "diagram"  # diagram, chart, drawing, flowchart
    style: str = "simple"  # simple, detailed, blackboard
    language: str = "en"
    subject: Optional[str] = None
    grade_level: Optional[int] = None


class VisualAidResponse(BaseModel):
    """Visual aid generation response model"""
    image_url: str
    description: str
    instructions: str
    materials_needed: List[str]
    drawing_steps: List[str]


@router.post("/generate", response_model=VisualAidResponse)
async def generate_visual_aid(request: VisualAidRequest):
    """
    Generate simple visual aids for blackboard replication

    Creates line drawings, charts, and diagrams that teachers can easily
    replicate on a blackboard to explain concepts
    """
    try:
        # Generate visual aid using the service
        result = await visual_service.generate_visual_aid(
            description=request.description,
            aid_type=request.type,
            style=request.style,
            language=request.language,
            subject=request.subject,
            grade_level=request.grade_level
        )

        return VisualAidResponse(
            image_url=result["image_url"],
            description=result["description"],
            instructions=result["instructions"],
            materials_needed=result["materials_needed"],
            drawing_steps=result["drawing_steps"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Visual aid generation failed: {str(e)}")


@router.get("/templates")
async def get_visual_templates():
    """Get available visual aid templates"""
    return {
        "templates": [
            {
                "id": "water_cycle",
                "name": "Water Cycle Diagram",
                "subject": "science",
                "grade_levels": [3, 4, 5],
                "type": "diagram"
            },
            {
                "id": "number_line",
                "name": "Number Line",
                "subject": "mathematics",
                "grade_levels": [1, 2, 3],
                "type": "chart"
            },
            {
                "id": "plant_parts",
                "name": "Parts of a Plant",
                "subject": "science",
                "grade_levels": [2, 3, 4],
                "type": "diagram"
            }
        ]
    }
