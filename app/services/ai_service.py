"""
AI Service for Google Gemini integration
"""

import google.generativeai as genai
from typing import Optional, List, Dict, Any
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI operations using Google Gemini"""
    
    def __init__(self):
        """Initialize the AI service"""
        if settings.GOOGLE_API_KEY and settings.GOOGLE_API_KEY.strip():
            try:
                genai.configure(api_key=settings.GOOGLE_API_KEY)
                # Use current Gemini model names
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                self.vision_model = genai.GenerativeModel('gemini-1.5-flash')
                logger.info("Gemini AI models initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini models: {str(e)}")
                self.model = None
                self.vision_model = None
        else:
            logger.warning("Google API key not configured")
            self.model = None
            self.vision_model = None
    
    async def generate_content(
        self,
        prompt: str,
        language: str = "en",
        grade_levels: List[int] = None,
        subject: Optional[str] = None,
        cultural_context: Optional[str] = None,
        content_type: str = "story"
    ) -> Dict[str, Any]:
        """
        Generate educational content using Gemini
        
        Args:
            prompt: The content generation prompt
            language: Target language code
            grade_levels: List of grade levels to target
            subject: Subject area
            cultural_context: Cultural context for localization
            content_type: Type of content to generate
            
        Returns:
            Generated content with metadata
        """
        if not self.model:
            raise Exception("AI model not initialized. Please check API key.")
        
        try:
            # Build enhanced prompt with cultural context
            enhanced_prompt = self._build_content_prompt(
                prompt, language, grade_levels, subject, cultural_context, content_type
            )

            # Configure generation parameters
            generation_config = genai.types.GenerationConfig(
                temperature=0.7,
                top_p=0.8,
                top_k=40,
                max_output_tokens=2048,
            )

            # Generate content
            response = self.model.generate_content(
                enhanced_prompt,
                generation_config=generation_config
            )

            # Check if response was blocked
            if response.candidates and response.candidates[0].finish_reason.name == "SAFETY":
                logger.warning("Content generation blocked by safety filters")
                raise Exception("Content was blocked by safety filters. Please try a different prompt.")

            if not response.text:
                logger.warning("Empty response from Gemini")
                raise Exception("No content generated. Please try again with a different prompt.")

            from datetime import datetime, timezone
            return {
                "content": response.text.strip(),
                "language": language,
                "grade_level": grade_levels[0] if grade_levels else 1,
                "subject": subject,
                "metadata": {
                    "prompt": prompt,
                    "content_type": content_type,
                    "cultural_context": cultural_context,
                    "word_count": len(response.text.split()),
                    "generated_at": datetime.now(timezone.utc).isoformat()
                }
            }

        except Exception as e:
            logger.error(f"Error generating content: {str(e)}")
            # Provide fallback content for demo purposes
            fallback_content = self._get_fallback_content(prompt, language, content_type)
            if fallback_content:
                return fallback_content
            raise Exception(f"Content generation failed: {str(e)}")
    
    async def analyze_image(self, image_data: bytes, prompt: str = None) -> Dict[str, Any]:
        """
        Analyze image using Gemini Vision

        Args:
            image_data: Image bytes
            prompt: Optional analysis prompt

        Returns:
            Analysis results
        """
        if not self.vision_model:
            raise Exception("Vision model not initialized. Please check API key.")

        try:
            import PIL.Image
            import io

            # Convert bytes to PIL Image
            image = PIL.Image.open(io.BytesIO(image_data))

            # Default prompt for textbook analysis
            if not prompt:
                prompt = """
Analyze this textbook page image and provide a detailed analysis in the following format:

SUBJECT: [Identify the subject - Mathematics, Science, Social Studies, Language, etc.]
GRADE_LEVEL: [Estimate grade level 1-10 based on content complexity]
MAIN_TOPIC: [Primary topic or concept being taught]
KEY_CONCEPTS: [List 3-5 key concepts covered]
TEXT_CONTENT: [Extract all readable text from the page]
VISUAL_ELEMENTS: [Describe any diagrams, charts, images, or illustrations]
EXERCISES: [List any questions, problems, or activities present]
DIFFICULTY_LEVEL: [Easy, Medium, Hard]
LANGUAGE: [Identify the language of the content]

Provide clear, structured information that can help generate differentiated worksheets for different grade levels.
"""

            # Generate analysis using Gemini Vision
            response = self.vision_model.generate_content([prompt, image])

            if not response.text:
                raise Exception("No analysis generated from image")

            # Parse the response to extract structured data
            analysis_text = response.text.strip()
            parsed_data = self._parse_image_analysis(analysis_text)

            return {
                "status": "success",
                "extracted_text": parsed_data.get("text_content", ""),
                "detected_elements": parsed_data.get("visual_elements", []),
                "subject_detected": parsed_data.get("subject", "general"),
                "grade_level_detected": parsed_data.get("grade_level", 5),
                "main_topic": parsed_data.get("main_topic", ""),
                "key_concepts": parsed_data.get("key_concepts", []),
                "exercises": parsed_data.get("exercises", []),
                "difficulty_level": parsed_data.get("difficulty_level", "medium"),
                "language": parsed_data.get("language", "en"),
                "full_analysis": analysis_text
            }

        except Exception as e:
            logger.error(f"Error analyzing image: {str(e)}")
            # Provide fallback analysis
            return {
                "status": "partial_success",
                "extracted_text": "Unable to extract text from image",
                "detected_elements": ["text", "possible_diagrams"],
                "subject_detected": "general",
                "grade_level_detected": 5,
                "main_topic": "Educational content",
                "key_concepts": ["Basic concepts"],
                "exercises": ["Practice questions may be present"],
                "difficulty_level": "medium",
                "language": "en",
                "full_analysis": f"Image analysis failed: {str(e)}",
                "note": "This is a fallback response. Please check your API key and image quality."
            }
    
    def _build_content_prompt(
        self,
        prompt: str,
        language: str,
        grade_levels: List[int],
        subject: Optional[str],
        cultural_context: Optional[str],
        content_type: str
    ) -> str:
        """Build enhanced prompt for content generation"""
        
        language_names = {
            "en": "English",
            "hi": "Hindi",
            "mr": "Marathi",
            "gu": "Gujarati",
            "ta": "Tamil",
            "te": "Telugu",
            "kn": "Kannada",
            "ml": "Malayalam",
            "bn": "Bengali",
            "pa": "Punjabi",
            "or": "Odia",
            "as": "Assamese"
        }
        
        # Get regional context for cultural relevance
        from app.services.language_service import LanguageService
        lang_service = LanguageService()
        regional_context = lang_service.get_regional_context(language)

        # Build cultural examples
        cultural_examples = []
        if regional_context:
            cultural_examples.extend([
                f"Festivals: {', '.join(regional_context.get('festivals', [])[:3])}",
                f"Foods: {', '.join(regional_context.get('foods', [])[:3])}",
                f"Animals: {', '.join(regional_context.get('animals', [])[:3])}",
                f"Crops: {', '.join(regional_context.get('crops', [])[:3])}"
            ])

        enhanced_prompt = f"""
You are an expert educational content creator for Indian multi-grade classrooms in rural and semi-urban areas.

TASK: {prompt}

REQUIREMENTS:
- Language: {language_names.get(language, language)}
- Target Grade Levels: {', '.join(map(str, grade_levels)) if grade_levels else 'Primary grades (1-5)'}
- Subject: {subject if subject else 'General Education'}
- Content Type: {content_type}

CULTURAL CONTEXT:
{chr(10).join(cultural_examples) if cultural_examples else 'Use general Indian cultural references'}

GUIDELINES:
1. Use simple, clear language appropriate for the target grade levels
2. Include relatable examples from Indian rural/semi-urban life
3. Reference local festivals, foods, animals, and farming practices
4. Add moral values and life lessons naturally
5. Make content interactive and engaging
6. Ensure content works for multi-grade teaching (different difficulty levels)
7. Keep sentences short and vocabulary age-appropriate
8. Include practical examples students can relate to

{f"ADDITIONAL CONTEXT: {cultural_context}" if cultural_context else ""}

Generate educational content that a teacher can immediately use in their classroom. Make it culturally relevant and engaging for Indian students.
"""

        return enhanced_prompt.strip()

    def _get_fallback_content(self, prompt: str, language: str, content_type: str) -> Optional[Dict[str, Any]]:
        """Provide fallback content when AI generation fails"""

        fallback_stories = {
            "en": {
                "story": "Once upon a time, in a small village, there lived a farmer named Raman. He worked hard in his fields every day, growing rice and vegetables. One day, he discovered that different types of soil helped different crops grow better. The black soil was perfect for cotton, while the red soil was great for groundnuts. Raman learned that understanding soil types helped him become a better farmer and feed his family well.",
                "explanation": "This is an important concept that helps us understand the world around us. Just like how different tools are used for different jobs, different things in nature have different purposes and characteristics.",
                "worksheet": "1. What did Raman grow in his fields?\n2. Which soil was good for cotton?\n3. Why is it important to understand different types of soil?"
            },
            "hi": {
                "story": "एक बार की बात है, एक छोटे से गांव में रमन नाम का एक किसान रहता था। वह हर दिन अपने खेतों में मेहनत करता था और चावल और सब्जियां उगाता था। एक दिन उसने पाया कि अलग-अलग मिट्टी से अलग-अलग फसलें बेहतर उगती हैं।",
                "explanation": "यह एक महत्वपूर्ण विषय है जो हमें अपने आसपास की दुनिया को समझने में मदद करता है।",
                "worksheet": "1. रमन अपने खेतों में क्या उगाता था?\n2. कपास के लिए कौन सी मिट्टी अच्छी थी?\n3. अलग-अलग मिट्टी को समझना क्यों जरूरी है?"
            }
        }

        lang_content = fallback_stories.get(language, fallback_stories["en"])
        content = lang_content.get(content_type, lang_content["explanation"])

        return {
            "content": content,
            "language": language,
            "grade_level": 3,
            "subject": "general",
            "metadata": {
                "prompt": prompt,
                "content_type": content_type,
                "is_fallback": True,
                "note": "This is fallback content. Please check your API key and try again."
            }
        }

    def _parse_image_analysis(self, analysis_text: str) -> Dict[str, Any]:
        """Parse structured analysis text into dictionary"""
        parsed = {}

        try:
            lines = analysis_text.split('\n')

            for line in lines:
                line = line.strip()
                if not line:
                    continue

                # Check for section headers
                if line.startswith('SUBJECT:'):
                    parsed['subject'] = line.replace('SUBJECT:', '').strip().lower()
                elif line.startswith('GRADE_LEVEL:'):
                    try:
                        grade_text = line.replace('GRADE_LEVEL:', '').strip()
                        # Extract number from text like "Grade 5" or "5"
                        import re
                        grade_match = re.search(r'\d+', grade_text)
                        parsed['grade_level'] = int(grade_match.group()) if grade_match else 5
                    except:
                        parsed['grade_level'] = 5
                elif line.startswith('MAIN_TOPIC:'):
                    parsed['main_topic'] = line.replace('MAIN_TOPIC:', '').strip()
                elif line.startswith('KEY_CONCEPTS:'):
                    concepts_text = line.replace('KEY_CONCEPTS:', '').strip()
                    parsed['key_concepts'] = [c.strip() for c in concepts_text.split(',') if c.strip()]
                elif line.startswith('TEXT_CONTENT:'):
                    parsed['text_content'] = line.replace('TEXT_CONTENT:', '').strip()
                elif line.startswith('VISUAL_ELEMENTS:'):
                    elements_text = line.replace('VISUAL_ELEMENTS:', '').strip()
                    parsed['visual_elements'] = [e.strip() for e in elements_text.split(',') if e.strip()]
                elif line.startswith('EXERCISES:'):
                    exercises_text = line.replace('EXERCISES:', '').strip()
                    parsed['exercises'] = [e.strip() for e in exercises_text.split(',') if e.strip()]
                elif line.startswith('DIFFICULTY_LEVEL:'):
                    parsed['difficulty_level'] = line.replace('DIFFICULTY_LEVEL:', '').strip().lower()
                elif line.startswith('LANGUAGE:'):
                    lang_text = line.replace('LANGUAGE:', '').strip().lower()
                    # Map common language names to codes
                    lang_map = {
                        'english': 'en', 'hindi': 'hi', 'marathi': 'mr',
                        'gujarati': 'gu', 'tamil': 'ta', 'telugu': 'te'
                    }
                    parsed['language'] = lang_map.get(lang_text, lang_text)

        except Exception as e:
            logger.error(f"Error parsing image analysis: {str(e)}")

        # Set defaults for missing fields
        parsed.setdefault('subject', 'general')
        parsed.setdefault('grade_level', 5)
        parsed.setdefault('main_topic', 'Educational content')
        parsed.setdefault('key_concepts', ['Basic concepts'])
        parsed.setdefault('text_content', 'Content extracted from image')
        parsed.setdefault('visual_elements', ['text'])
        parsed.setdefault('exercises', [])
        parsed.setdefault('difficulty_level', 'medium')
        parsed.setdefault('language', 'en')

        return parsed
