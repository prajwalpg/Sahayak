"""
Educational Games Service
Generates interactive learning games and activities
"""

import random
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from app.services.ai_service import AIService
from app.services.language_service import LanguageService
from app.core.config import settings

logger = logging.getLogger(__name__)


class GamesService:
    """Service for generating educational games and activities"""
    
    def __init__(self):
        """Initialize the games service"""
        self.ai_service = AIService()
        self.language_service = LanguageService()
        
        # Game templates
        self.game_templates = self._load_game_templates()
        
        # Difficulty levels
        self.difficulty_levels = {
            'easy': {'grade_range': [1, 2, 3], 'complexity': 'simple'},
            'medium': {'grade_range': [3, 4, 5, 6], 'complexity': 'moderate'},
            'hard': {'grade_range': [6, 7, 8, 9, 10], 'complexity': 'complex'}
        }
    
    async def generate_game(
        self,
        game_type: str,
        subject: str,
        topic: str,
        grade_level: int,
        language: str = "en",
        difficulty: str = "medium",
        num_questions: int = 10
    ) -> Dict[str, Any]:
        """
        Generate an educational game
        
        Args:
            game_type: Type of game (quiz, word_match, fill_blank, math_puzzle, etc.)
            subject: Subject area
            topic: Specific topic
            grade_level: Target grade level
            language: Language for the game
            difficulty: Difficulty level
            num_questions: Number of questions/items
            
        Returns:
            Generated game data
        """
        try:
            # Check if it's a template-based game
            if game_type in self.game_templates:
                return await self._generate_template_game(
                    game_type, subject, topic, grade_level, language, difficulty, num_questions
                )
            
            # Generate custom game using AI
            return await self._generate_ai_game(
                game_type, subject, topic, grade_level, language, difficulty, num_questions
            )
            
        except Exception as e:
            logger.error(f"Game generation failed: {str(e)}")
            return self._get_fallback_game(game_type, subject, topic, language)
    
    async def _generate_template_game(
        self,
        game_type: str,
        subject: str,
        topic: str,
        grade_level: int,
        language: str,
        difficulty: str,
        num_questions: int
    ) -> Dict[str, Any]:
        """Generate game from predefined template"""
        
        template = self.game_templates[game_type]
        
        if game_type == "quiz":
            return await self._generate_quiz_game(subject, topic, grade_level, language, num_questions)
        elif game_type == "word_match":
            return await self._generate_word_match_game(subject, topic, grade_level, language, num_questions)
        elif game_type == "fill_blank":
            return await self._generate_fill_blank_game(subject, topic, grade_level, language, num_questions)
        elif game_type == "math_puzzle":
            return await self._generate_math_puzzle_game(topic, grade_level, language, num_questions)
        elif game_type == "memory_cards":
            return await self._generate_memory_cards_game(subject, topic, grade_level, language, num_questions)
        else:
            return await self._generate_ai_game(game_type, subject, topic, grade_level, language, difficulty, num_questions)
    
    async def _generate_quiz_game(
        self, subject: str, topic: str, grade_level: int, language: str, num_questions: int
    ) -> Dict[str, Any]:
        """Generate multiple choice quiz game"""
        
        # Build AI prompt for quiz generation
        quiz_prompt = f"""
Create a {num_questions}-question multiple choice quiz for Grade {grade_level} students.

Subject: {subject}
Topic: {topic}
Language: {language}
Grade Level: {grade_level}

Requirements:
1. Each question should have 4 options (A, B, C, D)
2. Questions should be age-appropriate and engaging
3. Include one correct answer and three plausible distractors
4. Use simple, clear language
5. Include cultural context relevant to Indian students

Format each question as:
QUESTION: [question text]
A) [option 1]
B) [option 2]
C) [option 3]
D) [option 4]
CORRECT: [A/B/C/D]
EXPLANATION: [brief explanation]

Generate {num_questions} questions following this format.
"""
        
        try:
            # Generate quiz using AI
            result = await self.ai_service.generate_content(
                prompt=quiz_prompt,
                language=language,
                grade_levels=[grade_level],
                subject=subject,
                content_type="quiz"
            )
            
            # Parse the generated quiz
            questions = self._parse_quiz_content(result["content"])
            
            return {
                "game_type": "quiz",
                "title": f"{topic} Quiz",
                "subject": subject,
                "topic": topic,
                "grade_level": grade_level,
                "language": language,
                "questions": questions,
                "total_questions": len(questions),
                "time_limit": len(questions) * 60,  # 1 minute per question
                "instructions": self._get_game_instructions("quiz", language),
                "scoring": {
                    "correct_points": 10,
                    "wrong_points": 0,
                    "max_score": len(questions) * 10
                }
            }
            
        except Exception as e:
            logger.error(f"Quiz generation failed: {str(e)}")
            return self._get_fallback_quiz(subject, topic, language, num_questions)
    
    async def _generate_word_match_game(
        self, subject: str, topic: str, grade_level: int, language: str, num_pairs: int
    ) -> Dict[str, Any]:
        """Generate word matching game"""
        
        # Build AI prompt for word pairs
        word_prompt = f"""
Create {num_pairs} word pairs for a matching game for Grade {grade_level} students.

Subject: {subject}
Topic: {topic}
Language: {language}

Create pairs where students match:
- Terms with definitions
- Words with meanings
- Concepts with examples
- Questions with answers

Format each pair as:
PAIR: [word/term] | [definition/meaning/answer]

Make sure the pairs are:
1. Age-appropriate for Grade {grade_level}
2. Related to {topic} in {subject}
3. Clear and unambiguous
4. Culturally relevant to Indian students

Generate {num_pairs} pairs.
"""
        
        try:
            result = await self.ai_service.generate_content(
                prompt=word_prompt,
                language=language,
                grade_levels=[grade_level],
                subject=subject,
                content_type="word_pairs"
            )
            
            # Parse word pairs
            pairs = self._parse_word_pairs(result["content"])
            
            # Create shuffled lists for the game
            left_items = [pair["left"] for pair in pairs]
            right_items = [pair["right"] for pair in pairs]
            random.shuffle(right_items)
            
            return {
                "game_type": "word_match",
                "title": f"{topic} Word Matching",
                "subject": subject,
                "topic": topic,
                "grade_level": grade_level,
                "language": language,
                "left_items": left_items,
                "right_items": right_items,
                "correct_pairs": pairs,
                "total_pairs": len(pairs),
                "time_limit": len(pairs) * 45,  # 45 seconds per pair
                "instructions": self._get_game_instructions("word_match", language),
                "scoring": {
                    "correct_points": 5,
                    "wrong_points": -1,
                    "max_score": len(pairs) * 5
                }
            }
            
        except Exception as e:
            logger.error(f"Word match generation failed: {str(e)}")
            return self._get_fallback_word_match(subject, topic, language, num_pairs)
    
    async def _generate_math_puzzle_game(
        self, topic: str, grade_level: int, language: str, num_problems: int
    ) -> Dict[str, Any]:
        """Generate math puzzle game"""
        
        # Generate math problems based on grade level and topic
        problems = []
        
        if topic.lower() in ["addition", "जोड़"]:
            problems = self._generate_addition_problems(grade_level, num_problems)
        elif topic.lower() in ["subtraction", "घटाव"]:
            problems = self._generate_subtraction_problems(grade_level, num_problems)
        elif topic.lower() in ["multiplication", "गुणा"]:
            problems = self._generate_multiplication_problems(grade_level, num_problems)
        elif topic.lower() in ["division", "भाग"]:
            problems = self._generate_division_problems(grade_level, num_problems)
        else:
            problems = self._generate_mixed_problems(grade_level, num_problems)
        
        return {
            "game_type": "math_puzzle",
            "title": f"{topic} Math Puzzles",
            "subject": "mathematics",
            "topic": topic,
            "grade_level": grade_level,
            "language": language,
            "problems": problems,
            "total_problems": len(problems),
            "time_limit": len(problems) * 90,  # 90 seconds per problem
            "instructions": self._get_game_instructions("math_puzzle", language),
            "scoring": {
                "correct_points": 15,
                "wrong_points": 0,
                "hint_penalty": -2,
                "max_score": len(problems) * 15
            }
        }
    
    def _generate_addition_problems(self, grade_level: int, num_problems: int) -> List[Dict]:
        """Generate addition problems based on grade level"""
        problems = []
        
        # Adjust difficulty based on grade level
        if grade_level <= 2:
            max_num = 20
        elif grade_level <= 4:
            max_num = 100
        else:
            max_num = 1000
        
        for i in range(num_problems):
            a = random.randint(1, max_num)
            b = random.randint(1, max_num)
            answer = a + b
            
            # Generate wrong options
            wrong_options = []
            for _ in range(3):
                wrong = answer + random.randint(-10, 10)
                if wrong != answer and wrong > 0 and wrong not in wrong_options:
                    wrong_options.append(wrong)
            
            while len(wrong_options) < 3:
                wrong_options.append(answer + random.randint(1, 20))
            
            options = [answer] + wrong_options[:3]
            random.shuffle(options)
            
            problems.append({
                "question": f"{a} + {b} = ?",
                "answer": answer,
                "options": options,
                "hint": f"Think: {a} + {b}. You can count up from {a}.",
                "explanation": f"{a} + {b} = {answer}"
            })
        
        return problems
    
    def _parse_quiz_content(self, content: str) -> List[Dict]:
        """Parse AI-generated quiz content"""
        questions = []
        lines = content.split('\n')
        current_question = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith('QUESTION:'):
                if current_question:
                    questions.append(current_question)
                current_question = {
                    "question": line.replace('QUESTION:', '').strip(),
                    "options": [],
                    "correct": "",
                    "explanation": ""
                }
            elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                if current_question:
                    current_question["options"].append(line)
            elif line.startswith('CORRECT:'):
                if current_question:
                    current_question["correct"] = line.replace('CORRECT:', '').strip()
            elif line.startswith('EXPLANATION:'):
                if current_question:
                    current_question["explanation"] = line.replace('EXPLANATION:', '').strip()
        
        if current_question:
            questions.append(current_question)
        
        return questions[:10]  # Limit to 10 questions
    
    def _parse_word_pairs(self, content: str) -> List[Dict]:
        """Parse AI-generated word pairs"""
        pairs = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith('PAIR:'):
                pair_text = line.replace('PAIR:', '').strip()
                if '|' in pair_text:
                    left, right = pair_text.split('|', 1)
                    pairs.append({
                        "left": left.strip(),
                        "right": right.strip()
                    })
        
        return pairs[:15]  # Limit to 15 pairs
    
    def _get_game_instructions(self, game_type: str, language: str) -> str:
        """Get game instructions in specified language"""
        instructions = {
            "en": {
                "quiz": "Choose the correct answer for each question. You have 1 minute per question.",
                "word_match": "Match the words on the left with their correct meanings on the right.",
                "math_puzzle": "Solve each math problem. Use hints if you need help.",
                "memory_cards": "Find matching pairs by clicking on cards. Remember their positions!"
            },
            "hi": {
                "quiz": "हर सवाल के लिए सही जवाब चुनें। आपके पास हर सवाल के लिए 1 मिनट है।",
                "word_match": "बाईं ओर के शब्दों को दाईं ओर के सही अर्थों से मिलाएं।",
                "math_puzzle": "हर गणित की समस्या को हल करें। जरूरत हो तो संकेत का उपयोग करें।",
                "memory_cards": "कार्ड पर क्लिक करके मैचिंग जोड़े खोजें। उनकी स्थिति याद रखें!"
            }
        }
        
        return instructions.get(language, instructions["en"]).get(game_type, "Follow the game rules and have fun learning!")
    
    def _load_game_templates(self) -> Dict[str, Dict]:
        """Load predefined game templates"""
        return {
            "quiz": {
                "type": "multiple_choice",
                "description": "Multiple choice questions with 4 options",
                "subjects": ["all"]
            },
            "word_match": {
                "type": "matching",
                "description": "Match words with their meanings or definitions",
                "subjects": ["language", "science", "social_studies"]
            },
            "fill_blank": {
                "type": "completion",
                "description": "Fill in the missing words in sentences",
                "subjects": ["language", "science"]
            },
            "math_puzzle": {
                "type": "problem_solving",
                "description": "Solve mathematical problems and puzzles",
                "subjects": ["mathematics"]
            },
            "memory_cards": {
                "type": "memory",
                "description": "Memory game with educational content",
                "subjects": ["all"]
            }
        }
    
    def _get_fallback_game(self, game_type: str, subject: str, topic: str, language: str) -> Dict[str, Any]:
        """Provide fallback game when generation fails"""
        return {
            "game_type": game_type,
            "title": f"{topic} Learning Game",
            "subject": subject,
            "topic": topic,
            "grade_level": 3,
            "language": language,
            "status": "fallback",
            "message": "Game generation failed. Please try again.",
            "simple_activity": f"Practice {topic} concepts through discussion and examples.",
            "instructions": "This is a fallback activity. Try generating the game again."
        }

    def get_available_games(self) -> Dict[str, List[Dict]]:
        """Get list of available game types"""
        return {
            "game_types": [
                {
                    "id": "quiz",
                    "name": "Quiz Game",
                    "description": "Multiple choice questions",
                    "subjects": ["all"],
                    "min_grade": 1,
                    "max_grade": 10
                },
                {
                    "id": "word_match",
                    "name": "Word Matching",
                    "description": "Match words with definitions",
                    "subjects": ["language", "science", "social_studies"],
                    "min_grade": 2,
                    "max_grade": 8
                },
                {
                    "id": "math_puzzle",
                    "name": "Math Puzzles",
                    "description": "Solve mathematical problems",
                    "subjects": ["mathematics"],
                    "min_grade": 1,
                    "max_grade": 10
                },
                {
                    "id": "memory_cards",
                    "name": "Memory Cards",
                    "description": "Memory game with educational content",
                    "subjects": ["all"],
                    "min_grade": 1,
                    "max_grade": 6
                }
            ]
        }
