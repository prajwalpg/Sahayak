"""
Educational Games API endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from app.services.games_service import GamesService

router = APIRouter()

# Initialize games service
games_service = GamesService()


class GameRequest(BaseModel):
    """Request model for game generation"""
    game_type: str
    subject: str
    topic: str
    grade_level: int
    language: str = "en"
    difficulty: str = "medium"
    num_questions: int = 10


class GameResponse(BaseModel):
    """Response model for generated games"""
    game_type: str
    title: str
    subject: str
    topic: str
    grade_level: int
    language: str
    instructions: str
    content: Dict[str, Any]
    scoring: Optional[Dict[str, Any]] = None
    time_limit: Optional[int] = None


class GameListResponse(BaseModel):
    """Response model for available games list"""
    game_types: List[Dict[str, Any]]


@router.post("/generate", response_model=Dict[str, Any])
async def generate_game(request: GameRequest):
    """
    Generate an educational game
    
    Creates interactive learning games based on subject, topic, and grade level
    """
    try:
        # Validate game type
        available_games = games_service.get_available_games()
        valid_game_types = [game["id"] for game in available_games["game_types"]]
        
        if request.game_type not in valid_game_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid game type. Available types: {', '.join(valid_game_types)}"
            )
        
        # Validate grade level
        if not 1 <= request.grade_level <= 10:
            raise HTTPException(status_code=400, detail="Grade level must be between 1 and 10")
        
        # Validate number of questions
        if not 1 <= request.num_questions <= 50:
            raise HTTPException(status_code=400, detail="Number of questions must be between 1 and 50")
        
        # Generate the game
        game_data = await games_service.generate_game(
            game_type=request.game_type,
            subject=request.subject,
            topic=request.topic,
            grade_level=request.grade_level,
            language=request.language,
            difficulty=request.difficulty,
            num_questions=request.num_questions
        )
        
        if game_data.get("status") == "fallback":
            return {
                "status": "partial_success",
                "message": "Game generated with fallback content",
                "game": game_data
            }
        
        return {
            "status": "success",
            "message": "Game generated successfully",
            "game": game_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Game generation failed: {str(e)}")


@router.get("/types", response_model=GameListResponse)
async def get_game_types():
    """
    Get available game types
    
    Returns list of all available educational game types with their descriptions
    """
    try:
        return games_service.get_available_games()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get game types: {str(e)}")


@router.post("/quiz", response_model=Dict[str, Any])
async def generate_quiz(
    subject: str,
    topic: str,
    grade_level: int,
    language: str = "en",
    num_questions: int = 10
):
    """
    Generate a quiz game specifically
    
    Quick endpoint for generating quiz games
    """
    try:
        request = GameRequest(
            game_type="quiz",
            subject=subject,
            topic=topic,
            grade_level=grade_level,
            language=language,
            num_questions=num_questions
        )
        
        return await generate_game(request)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quiz generation failed: {str(e)}")


@router.post("/math-puzzle", response_model=Dict[str, Any])
async def generate_math_puzzle(
    topic: str,
    grade_level: int,
    language: str = "en",
    num_problems: int = 10
):
    """
    Generate math puzzle game specifically
    
    Quick endpoint for generating math puzzle games
    """
    try:
        request = GameRequest(
            game_type="math_puzzle",
            subject="mathematics",
            topic=topic,
            grade_level=grade_level,
            language=language,
            num_questions=num_problems
        )
        
        return await generate_game(request)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Math puzzle generation failed: {str(e)}")


@router.post("/word-match", response_model=Dict[str, Any])
async def generate_word_match(
    subject: str,
    topic: str,
    grade_level: int,
    language: str = "en",
    num_pairs: int = 8
):
    """
    Generate word matching game specifically
    
    Quick endpoint for generating word matching games
    """
    try:
        request = GameRequest(
            game_type="word_match",
            subject=subject,
            topic=topic,
            grade_level=grade_level,
            language=language,
            num_questions=num_pairs
        )
        
        return await generate_game(request)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Word match generation failed: {str(e)}")


@router.get("/subjects")
async def get_supported_subjects():
    """Get list of supported subjects for games"""
    return {
        "subjects": [
            {
                "id": "mathematics",
                "name": "Mathematics",
                "topics": ["addition", "subtraction", "multiplication", "division", "fractions", "geometry"]
            },
            {
                "id": "science",
                "name": "Science",
                "topics": ["plants", "animals", "water cycle", "solar system", "human body", "weather"]
            },
            {
                "id": "language",
                "name": "Language Arts",
                "topics": ["vocabulary", "grammar", "reading comprehension", "spelling", "writing"]
            },
            {
                "id": "social_studies",
                "name": "Social Studies",
                "topics": ["geography", "history", "civics", "culture", "festivals", "community helpers"]
            }
        ]
    }


@router.get("/difficulty-levels")
async def get_difficulty_levels():
    """Get available difficulty levels"""
    return {
        "difficulty_levels": [
            {
                "id": "easy",
                "name": "Easy",
                "description": "Simple concepts for beginners",
                "grade_range": [1, 2, 3]
            },
            {
                "id": "medium",
                "name": "Medium",
                "description": "Moderate difficulty for developing learners",
                "grade_range": [3, 4, 5, 6]
            },
            {
                "id": "hard",
                "name": "Hard",
                "description": "Complex concepts for advanced learners",
                "grade_range": [6, 7, 8, 9, 10]
            }
        ]
    }


@router.post("/validate-answer")
async def validate_game_answer(
    game_type: str,
    question_id: str,
    user_answer: str,
    correct_answer: str
):
    """
    Validate a game answer
    
    Checks if the user's answer is correct and provides feedback
    """
    try:
        is_correct = user_answer.strip().lower() == correct_answer.strip().lower()
        
        feedback = {
            "correct": is_correct,
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "points": 10 if is_correct else 0
        }
        
        if is_correct:
            feedback["message"] = "Correct! Well done!"
        else:
            feedback["message"] = f"Incorrect. The correct answer is: {correct_answer}"
        
        return feedback
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Answer validation failed: {str(e)}")


@router.get("/leaderboard/{game_type}")
async def get_game_leaderboard(game_type: str, limit: int = 10):
    """
    Get leaderboard for a specific game type
    
    Note: This is a placeholder for future implementation with user accounts
    """
    return {
        "game_type": game_type,
        "leaderboard": [
            {"rank": 1, "player": "Student A", "score": 95, "time": "2:30"},
            {"rank": 2, "player": "Student B", "score": 88, "time": "3:15"},
            {"rank": 3, "player": "Student C", "score": 82, "time": "2:45"}
        ],
        "note": "This is sample data. Real leaderboard requires user authentication."
    }
