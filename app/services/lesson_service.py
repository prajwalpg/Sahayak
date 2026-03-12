"""
Lesson Planning Service
Generates comprehensive lesson plans for multi-grade classrooms
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from app.services.ai_service import AIService
from app.services.language_service import LanguageService
from app.core.config import settings

logger = logging.getLogger(__name__)


class LessonPlannerService:
    """Service for generating lesson plans and educational schedules"""
    
    def __init__(self):
        """Initialize the lesson planner service"""
        self.ai_service = AIService()
        self.language_service = LanguageService()
        
        # Lesson plan templates
        self.lesson_templates = self._load_lesson_templates()
        
        # Indian curriculum standards
        self.curriculum_standards = self._load_curriculum_standards()
        
        # Time allocations for different activities
        self.time_allocations = {
            "introduction": 10,  # minutes
            "main_activity": 25,
            "practice": 15,
            "assessment": 10,
            "closure": 5
        }
    
    async def generate_lesson_plan(
        self,
        subject: str,
        topic: str,
        grade_levels: List[int],
        duration: int,
        language: str = "en",
        teaching_style: str = "interactive",
        resources_available: List[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive lesson plan
        
        Args:
            subject: Subject area
            topic: Specific topic to teach
            grade_levels: List of grade levels in the classroom
            duration: Lesson duration in minutes
            language: Language for the lesson plan
            teaching_style: Teaching approach (interactive, traditional, inquiry-based)
            resources_available: Available teaching resources
            
        Returns:
            Complete lesson plan with activities and assessments
        """
        try:
            # Determine primary and secondary grade levels
            primary_grade = min(grade_levels)
            secondary_grade = max(grade_levels) if len(grade_levels) > 1 else primary_grade
            
            # Get curriculum standards for the topic
            standards = self._get_relevant_standards(subject, topic, grade_levels)
            
            # Generate lesson content using AI
            lesson_content = await self._generate_lesson_content(
                subject, topic, grade_levels, language, teaching_style
            )
            
            # Create differentiated activities
            activities = await self._create_differentiated_activities(
                subject, topic, grade_levels, duration, language, resources_available
            )
            
            # Generate assessment strategies
            assessments = await self._create_assessment_strategies(
                subject, topic, grade_levels, language
            )
            
            # Create resource list
            resources = self._compile_resource_list(
                subject, topic, grade_levels, resources_available
            )
            
            # Generate time allocation
            time_breakdown = self._allocate_lesson_time(duration, len(activities))
            
            return {
                "lesson_id": f"lesson_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "title": f"{topic} - {subject}",
                "subject": subject,
                "topic": topic,
                "grade_levels": grade_levels,
                "duration": duration,
                "language": language,
                "teaching_style": teaching_style,
                "curriculum_standards": standards,
                "learning_objectives": lesson_content["objectives"],
                "lesson_overview": lesson_content["overview"],
                "time_breakdown": time_breakdown,
                "activities": activities,
                "differentiation_strategies": lesson_content["differentiation"],
                "assessment_methods": assessments,
                "required_resources": resources,
                "homework_suggestions": lesson_content["homework"],
                "extension_activities": lesson_content["extensions"],
                "cultural_connections": lesson_content["cultural_context"],
                "safety_considerations": lesson_content.get("safety", []),
                "preparation_notes": lesson_content["preparation"],
                "reflection_questions": lesson_content["reflection"]
            }
            
        except Exception as e:
            logger.error(f"Lesson plan generation failed: {str(e)}")
            return self._get_fallback_lesson_plan(subject, topic, grade_levels, duration, language)
    
    async def _generate_lesson_content(
        self,
        subject: str,
        topic: str,
        grade_levels: List[int],
        language: str,
        teaching_style: str
    ) -> Dict[str, Any]:
        """Generate core lesson content using AI"""
        
        grade_range = f"Grade {min(grade_levels)}" if len(grade_levels) == 1 else f"Grades {min(grade_levels)}-{max(grade_levels)}"
        
        content_prompt = f"""
Create a comprehensive lesson plan for {grade_range} students in a multi-grade Indian classroom.

Subject: {subject}
Topic: {topic}
Language: {language}
Teaching Style: {teaching_style}
Grade Levels: {grade_levels}

Generate the following components:

1. LEARNING OBJECTIVES (3-5 clear, measurable objectives)
2. LESSON OVERVIEW (brief summary of what will be covered)
3. DIFFERENTIATION STRATEGIES (how to adapt for different grade levels)
4. HOMEWORK SUGGESTIONS (appropriate for each grade level)
5. EXTENSION ACTIVITIES (for advanced learners)
6. CULTURAL CONTEXT (connections to Indian culture, festivals, local examples)
7. PREPARATION NOTES (what teacher needs to prepare beforehand)
8. REFLECTION QUESTIONS (for students to think about after the lesson)

Requirements:
- Age-appropriate for the specified grade levels
- Culturally relevant to Indian students
- Practical for resource-limited classrooms
- Engaging and interactive
- Clear and actionable

Format each section clearly with headers.
"""
        
        try:
            result = await self.ai_service.generate_content(
                prompt=content_prompt,
                language=language,
                grade_levels=grade_levels,
                subject=subject,
                content_type="lesson_plan"
            )
            
            # Parse the generated content
            return self._parse_lesson_content(result["content"])
            
        except Exception as e:
            logger.error(f"AI lesson content generation failed: {str(e)}")
            return self._get_default_lesson_content(subject, topic, grade_levels, language)
    
    async def _create_differentiated_activities(
        self,
        subject: str,
        topic: str,
        grade_levels: List[int],
        duration: int,
        language: str,
        resources_available: List[str]
    ) -> List[Dict[str, Any]]:
        """Create activities differentiated for multiple grade levels"""
        
        activities = []
        
        # Introduction activity (all grades together)
        intro_activity = {
            "name": "Topic Introduction",
            "type": "introduction",
            "duration": 10,
            "grade_levels": grade_levels,
            "description": f"Introduce {topic} using real-world examples and student experiences",
            "materials": ["blackboard", "chalk"],
            "instructions": [
                f"Ask students what they know about {topic}",
                "Write key points on the blackboard",
                "Connect to students' daily experiences",
                "Set learning goals for the lesson"
            ],
            "differentiation": "Use simpler language for younger students, more complex examples for older ones"
        }
        activities.append(intro_activity)
        
        # Main activity (differentiated by grade)
        if len(grade_levels) > 1:
            # Split activities for different grades
            younger_grades = [g for g in grade_levels if g <= 3]
            older_grades = [g for g in grade_levels if g > 3]
            
            if younger_grades:
                younger_activity = {
                    "name": f"{topic} Exploration (Younger Students)",
                    "type": "main_activity",
                    "duration": 20,
                    "grade_levels": younger_grades,
                    "description": f"Hands-on exploration of {topic} concepts",
                    "materials": ["simple materials", "pictures", "manipulatives"],
                    "instructions": [
                        "Use concrete examples and visual aids",
                        "Encourage hands-on exploration",
                        "Ask simple questions",
                        "Provide immediate feedback"
                    ],
                    "differentiation": "Focus on basic concepts with lots of visual support"
                }
                activities.append(younger_activity)
            
            if older_grades:
                older_activity = {
                    "name": f"{topic} Investigation (Older Students)",
                    "type": "main_activity",
                    "duration": 20,
                    "grade_levels": older_grades,
                    "description": f"In-depth investigation of {topic} principles",
                    "materials": ["textbooks", "worksheets", "research materials"],
                    "instructions": [
                        "Introduce more complex concepts",
                        "Encourage critical thinking",
                        "Use problem-solving approaches",
                        "Connect to broader applications"
                    ],
                    "differentiation": "Include abstract thinking and analysis"
                }
                activities.append(older_activity)
        else:
            # Single grade activity
            main_activity = {
                "name": f"{topic} Learning Activity",
                "type": "main_activity",
                "duration": 25,
                "grade_levels": grade_levels,
                "description": f"Interactive learning about {topic}",
                "materials": ["blackboard", "chalk", "textbooks"],
                "instructions": [
                    f"Explain key concepts of {topic}",
                    "Use examples relevant to students' lives",
                    "Encourage student participation",
                    "Check for understanding regularly"
                ],
                "differentiation": "Adjust complexity based on individual student needs"
            }
            activities.append(main_activity)
        
        # Practice activity (all grades, differentiated tasks)
        practice_activity = {
            "name": "Practice and Application",
            "type": "practice",
            "duration": 15,
            "grade_levels": grade_levels,
            "description": f"Students practice {topic} concepts through exercises",
            "materials": ["worksheets", "practice problems"],
            "instructions": [
                "Provide differentiated practice materials",
                "Circulate to help individual students",
                "Encourage peer collaboration",
                "Provide additional support as needed"
            ],
            "differentiation": "Different difficulty levels for different grades"
        }
        activities.append(practice_activity)
        
        # Assessment activity
        assessment_activity = {
            "name": "Quick Assessment",
            "type": "assessment",
            "duration": 8,
            "grade_levels": grade_levels,
            "description": "Check student understanding of key concepts",
            "materials": ["assessment sheets", "oral questions"],
            "instructions": [
                "Ask key questions to check understanding",
                "Use both oral and written assessment",
                "Note areas needing reinforcement",
                "Provide immediate feedback"
            ],
            "differentiation": "Adjust question complexity by grade level"
        }
        activities.append(assessment_activity)
        
        # Closure activity
        closure_activity = {
            "name": "Lesson Summary",
            "type": "closure",
            "duration": 7,
            "grade_levels": grade_levels,
            "description": "Summarize key learning points",
            "materials": ["blackboard"],
            "instructions": [
                "Review main concepts learned",
                "Connect to next lesson",
                "Assign homework if appropriate",
                "Answer any final questions"
            ],
            "differentiation": "Ensure all students understand key takeaways"
        }
        activities.append(closure_activity)
        
        return activities
    
    async def _create_assessment_strategies(
        self,
        subject: str,
        topic: str,
        grade_levels: List[int],
        language: str
    ) -> List[Dict[str, Any]]:
        """Create assessment strategies for the lesson"""
        
        assessments = []
        
        # Formative assessments
        formative = {
            "type": "formative",
            "name": "Ongoing Assessment",
            "methods": [
                "Observation during activities",
                "Quick oral questions",
                "Exit tickets",
                "Thumbs up/down understanding check"
            ],
            "frequency": "Throughout the lesson",
            "purpose": "Monitor understanding and adjust teaching"
        }
        assessments.append(formative)
        
        # Summative assessment
        summative = {
            "type": "summative",
            "name": "End-of-Lesson Assessment",
            "methods": [
                "Short quiz (5-10 questions)",
                "Practical demonstration",
                "Drawing or diagram creation",
                "Oral presentation"
            ],
            "frequency": "End of lesson",
            "purpose": "Evaluate learning objectives achievement"
        }
        assessments.append(summative)
        
        # Differentiated assessment
        if len(grade_levels) > 1:
            differentiated = {
                "type": "differentiated",
                "name": "Grade-Level Specific Assessment",
                "methods": [
                    f"Simpler questions for Grades {min(grade_levels)}-{min(grade_levels)+1}",
                    f"Complex analysis for Grades {max(grade_levels)-1}-{max(grade_levels)}",
                    "Choice in assessment format",
                    "Peer assessment opportunities"
                ],
                "frequency": "As needed",
                "purpose": "Accommodate different developmental levels"
            }
            assessments.append(differentiated)
        
        return assessments

    def _parse_lesson_content(self, content: str) -> Dict[str, Any]:
        """Parse AI-generated lesson content"""

        sections = {
            "objectives": [],
            "overview": "",
            "differentiation": [],
            "homework": [],
            "extensions": [],
            "cultural_context": [],
            "preparation": [],
            "reflection": []
        }

        lines = content.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()

            if 'LEARNING OBJECTIVES' in line.upper():
                current_section = 'objectives'
            elif 'LESSON OVERVIEW' in line.upper():
                current_section = 'overview'
            elif 'DIFFERENTIATION' in line.upper():
                current_section = 'differentiation'
            elif 'HOMEWORK' in line.upper():
                current_section = 'homework'
            elif 'EXTENSION' in line.upper():
                current_section = 'extensions'
            elif 'CULTURAL' in line.upper():
                current_section = 'cultural_context'
            elif 'PREPARATION' in line.upper():
                current_section = 'preparation'
            elif 'REFLECTION' in line.upper():
                current_section = 'reflection'
            elif line and current_section:
                if current_section == 'overview':
                    sections[current_section] += line + " "
                else:
                    if line.startswith(('-', '•', '*', '1.', '2.', '3.')):
                        sections[current_section].append(line)

        # Clean up overview
        sections['overview'] = sections['overview'].strip()

        return sections

    def _get_relevant_standards(self, subject: str, topic: str, grade_levels: List[int]) -> List[Dict]:
        """Get relevant curriculum standards"""

        # Simplified curriculum standards for Indian education
        standards_map = {
            "mathematics": {
                "addition": ["Number sense and operations", "Problem solving"],
                "subtraction": ["Number sense and operations", "Mental math"],
                "multiplication": ["Number patterns", "Problem solving"],
                "fractions": ["Number sense", "Real-world applications"],
                "geometry": ["Spatial reasoning", "Shape recognition"]
            },
            "science": {
                "plants": ["Living organisms", "Life processes", "Environment"],
                "animals": ["Living organisms", "Habitats", "Classification"],
                "water cycle": ["Natural processes", "Environment", "Weather"],
                "solar system": ["Earth and space", "Scientific inquiry"]
            },
            "language": {
                "reading": ["Comprehension", "Vocabulary", "Fluency"],
                "writing": ["Expression", "Grammar", "Communication"],
                "grammar": ["Language structure", "Communication skills"]
            }
        }

        subject_standards = standards_map.get(subject, {})
        topic_standards = subject_standards.get(topic.lower(), ["General learning"])

        return [
            {
                "standard": standard,
                "grade_levels": grade_levels,
                "description": f"Students will demonstrate understanding of {standard.lower()}"
            }
            for standard in topic_standards
        ]

    def _compile_resource_list(
        self,
        subject: str,
        topic: str,
        grade_levels: List[int],
        available_resources: List[str]
    ) -> Dict[str, List[str]]:
        """Compile list of required and optional resources"""

        # Basic resources always needed
        basic_resources = ["blackboard", "chalk", "textbooks", "notebooks", "pencils"]

        # Subject-specific resources
        subject_resources = {
            "mathematics": ["ruler", "compass", "calculator", "counting materials"],
            "science": ["magnifying glass", "simple experiments materials", "charts"],
            "language": ["story books", "picture cards", "writing materials"],
            "social_studies": ["maps", "pictures", "local examples"]
        }

        # Topic-specific resources
        topic_resources = {
            "plants": ["plant samples", "seeds", "soil"],
            "water cycle": ["water containers", "heat source"],
            "geometry": ["geometric shapes", "measuring tools"],
            "fractions": ["fraction strips", "pie charts"]
        }

        required = basic_resources + subject_resources.get(subject, [])
        optional = topic_resources.get(topic.lower(), [])

        # Filter based on available resources
        if available_resources:
            required = [r for r in required if r in available_resources or r in basic_resources]
            optional = [r for r in optional if r in available_resources]

        return {
            "required": required,
            "optional": optional,
            "alternatives": [
                "Use local materials when possible",
                "Adapt activities based on available resources",
                "Encourage student-brought materials"
            ]
        }

    def _allocate_lesson_time(self, total_duration: int, num_activities: int) -> Dict[str, int]:
        """Allocate time for different lesson components"""

        if total_duration <= 30:
            # Short lesson
            return {
                "introduction": 5,
                "main_activity": 15,
                "practice": 7,
                "assessment": 3
            }
        elif total_duration <= 45:
            # Standard lesson
            return {
                "introduction": 8,
                "main_activity": 20,
                "practice": 12,
                "assessment": 5
            }
        else:
            # Extended lesson
            return {
                "introduction": 10,
                "main_activity": 25,
                "practice": 15,
                "assessment": 8,
                "closure": 7
            }

    def _get_default_lesson_content(
        self, subject: str, topic: str, grade_levels: List[int], language: str
    ) -> Dict[str, Any]:
        """Provide default lesson content when AI generation fails"""

        return {
            "objectives": [
                f"Students will understand basic concepts of {topic}",
                f"Students will be able to identify key elements of {topic}",
                f"Students will apply {topic} knowledge to real situations"
            ],
            "overview": f"This lesson introduces students to {topic} in {subject}, using interactive activities and real-world examples.",
            "differentiation": [
                "Use visual aids for younger students",
                "Provide additional challenges for advanced learners",
                "Offer multiple ways to demonstrate understanding"
            ],
            "homework": [
                f"Practice exercises related to {topic}",
                "Find examples of {topic} at home or in the community",
                "Prepare questions for next lesson"
            ],
            "extensions": [
                f"Research more about {topic}",
                "Create a project related to the lesson",
                "Teach the concept to family members"
            ],
            "cultural_context": [
                f"Connect {topic} to local examples and traditions",
                "Use familiar objects and situations",
                "Include regional variations and practices"
            ],
            "preparation": [
                "Review lesson materials beforehand",
                "Prepare visual aids and examples",
                "Set up classroom for activities"
            ],
            "reflection": [
                f"What did you learn about {topic} today?",
                "How can you use this knowledge in daily life?",
                "What questions do you still have?"
            ]
        }

    def _get_fallback_lesson_plan(
        self, subject: str, topic: str, grade_levels: List[int], duration: int, language: str
    ) -> Dict[str, Any]:
        """Provide fallback lesson plan when generation fails"""

        return {
            "lesson_id": f"fallback_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "title": f"{topic} - {subject}",
            "subject": subject,
            "topic": topic,
            "grade_levels": grade_levels,
            "duration": duration,
            "language": language,
            "status": "fallback",
            "message": "Lesson plan generation failed. Using template.",
            "learning_objectives": [f"Learn about {topic}"],
            "lesson_overview": f"Basic lesson on {topic}",
            "activities": [
                {
                    "name": "Introduction",
                    "duration": 10,
                    "description": f"Introduce {topic} to students"
                },
                {
                    "name": "Main Activity",
                    "duration": duration - 20,
                    "description": f"Explore {topic} concepts"
                },
                {
                    "name": "Conclusion",
                    "duration": 10,
                    "description": "Summarize key points"
                }
            ],
            "required_resources": ["blackboard", "chalk", "textbooks"],
            "note": "This is a basic template. Please try generating again for detailed content."
        }

    def _load_lesson_templates(self) -> Dict[str, Dict]:
        """Load predefined lesson templates"""
        return {
            "interactive": {
                "description": "Student-centered with lots of participation",
                "activities": ["discussion", "group_work", "hands_on"]
            },
            "traditional": {
                "description": "Teacher-led with structured presentation",
                "activities": ["lecture", "demonstration", "practice"]
            },
            "inquiry_based": {
                "description": "Students discover concepts through investigation",
                "activities": ["questioning", "exploration", "discovery"]
            }
        }

    def _load_curriculum_standards(self) -> Dict[str, Dict]:
        """Load Indian curriculum standards"""
        return {
            "ncert_standards": {
                "mathematics": ["Number sense", "Algebra", "Geometry", "Data handling"],
                "science": ["Physical science", "Life science", "Natural resources"],
                "language": ["Reading", "Writing", "Speaking", "Listening"],
                "social_studies": ["History", "Geography", "Civics", "Economics"]
            }
        }
