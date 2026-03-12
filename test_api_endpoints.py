"""
Test API endpoints for advanced features
"""

import sys
import asyncio
sys.path.append('.')

from app.api.games import generate_game, GameRequest
from app.api.lessons import generate_lesson_plan, LessonPlanRequest

async def test_apis():
    print('Testing Advanced Feature APIs...')
    
    # Test Games API
    print('Testing Games API...')
    game_request = GameRequest(
        game_type='quiz',
        subject='science',
        topic='plants',
        grade_level=3,
        language='en',
        num_questions=5
    )
    
    try:
        game_result = await generate_game(game_request)
        print(f'  Game API: {game_result["status"]}')
        print(f'  Game Title: {game_result["game"]["title"]}')
    except Exception as e:
        print(f'  Game API Error: {str(e)}')
    
    # Test Lessons API
    print('Testing Lessons API...')
    lesson_request = LessonPlanRequest(
        subject='mathematics',
        topic='fractions',
        grade_levels=[4],
        duration=45,
        language='en'
    )
    
    try:
        lesson_result = await generate_lesson_plan(lesson_request)
        print(f'  Lesson API: {lesson_result["status"]}')
        print(f'  Lesson Title: {lesson_result["lesson_plan"]["title"]}')
    except Exception as e:
        print(f'  Lesson API Error: {str(e)}')
    
    print('API Testing Complete!')

if __name__ == "__main__":
    asyncio.run(test_apis())
