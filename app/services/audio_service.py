"""
Audio Processing Service
Handles text-to-speech, speech recognition, and reading assessments
"""

import os
import io
import logging
import tempfile
import wave
from typing import Dict, List, Optional, Any, Tuple
from gtts import gTTS
import speech_recognition as sr
from pydub import AudioSegment
from pydub.playback import play
import difflib
import re
from app.core.config import settings
from app.services.language_service import LanguageService

logger = logging.getLogger(__name__)


class AudioService:
    """Service for audio processing and speech analysis"""
    
    def __init__(self):
        """Initialize the audio service"""
        self.recognizer = sr.Recognizer()
        self.language_service = LanguageService()
        
        # Create audio output directory
        self.audio_dir = os.path.join("app", "static", "audio", "generated")
        os.makedirs(self.audio_dir, exist_ok=True)
        
        # Language codes for gTTS (Google Text-to-Speech)
        self.tts_languages = {
            'en': 'en',
            'hi': 'hi',
            'mr': 'mr',
            'gu': 'gu',
            'ta': 'ta',
            'te': 'te',
            'kn': 'kn',
            'ml': 'ml',
            'bn': 'bn',
            'pa': 'pa',
            'or': 'or',  # Odia might not be supported by gTTS
            'as': 'as'   # Assamese might not be supported by gTTS
        }
        
        # Speech recognition language codes
        self.sr_languages = {
            'en': 'en-IN',  # English (India)
            'hi': 'hi-IN',  # Hindi (India)
            'mr': 'mr-IN',  # Marathi (India)
            'gu': 'gu-IN',  # Gujarati (India)
            'ta': 'ta-IN',  # Tamil (India)
            'te': 'te-IN',  # Telugu (India)
            'kn': 'kn-IN',  # Kannada (India)
            'ml': 'ml-IN',  # Malayalam (India)
            'bn': 'bn-IN',  # Bengali (India)
            'pa': 'pa-IN',  # Punjabi (India)
        }
    
    async def text_to_speech(
        self,
        text: str,
        language: str = "en",
        voice_speed: str = "normal",
        voice_type: str = "female"
    ) -> Dict[str, Any]:
        """
        Convert text to speech in specified language
        
        Args:
            text: Text to convert to speech
            language: Language code
            voice_speed: Speed of speech (slow, normal, fast)
            voice_type: Voice type (currently not used by gTTS)
            
        Returns:
            Dictionary with audio file info
        """
        try:
            # Check if language is supported
            tts_lang = self.tts_languages.get(language, 'en')
            
            # Adjust speed
            slow = voice_speed == "slow"
            
            # Create TTS object
            tts = gTTS(text=text, lang=tts_lang, slow=slow)
            
            # Generate filename
            filename = f"tts_{language}_{hash(text) % 10000}.mp3"
            filepath = os.path.join(self.audio_dir, filename)
            
            # Save audio file
            tts.save(filepath)
            
            # Get audio duration (approximate)
            audio = AudioSegment.from_mp3(filepath)
            duration_seconds = len(audio) / 1000.0
            
            return {
                "status": "success",
                "audio_url": f"/static/audio/generated/{filename}",
                "duration": f"{duration_seconds:.1f} seconds",
                "language": language,
                "voice_type": voice_type,
                "text": text,
                "file_size": os.path.getsize(filepath)
            }
            
        except Exception as e:
            logger.error(f"Text-to-speech failed: {str(e)}")
            return {
                "status": "error",
                "message": f"Text-to-speech generation failed: {str(e)}",
                "fallback_text": text
            }
    
    async def assess_reading(
        self,
        audio_data: bytes,
        expected_text: str,
        language: str = "en",
        grade_level: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Assess reading quality from audio recording
        
        Args:
            audio_data: Audio file bytes
            expected_text: Text that should have been read
            language: Language of the text
            grade_level: Student's grade level
            
        Returns:
            Assessment results with scores and feedback
        """
        try:
            # Convert audio to text using speech recognition
            recognized_text = await self._speech_to_text(audio_data, language)
            
            if not recognized_text:
                return self._get_fallback_assessment("Could not recognize speech from audio")
            
            # Analyze reading accuracy
            accuracy_score = self._calculate_accuracy(expected_text, recognized_text)
            
            # Analyze fluency (based on audio characteristics)
            fluency_score = await self._analyze_fluency(audio_data, expected_text, language)
            
            # Generate pronunciation feedback
            pronunciation_feedback = self._analyze_pronunciation(expected_text, recognized_text)
            
            # Calculate overall score
            overall_score = (accuracy_score * 0.6 + fluency_score * 0.4)
            
            # Generate grade-appropriate feedback
            feedback = self._generate_reading_feedback(
                overall_score, accuracy_score, fluency_score, grade_level, language
            )
            
            # Provide improvement suggestions
            suggestions = self._get_improvement_suggestions(
                accuracy_score, fluency_score, pronunciation_feedback, language
            )
            
            return {
                "status": "success",
                "overall_score": round(overall_score, 1),
                "accuracy_score": round(accuracy_score, 1),
                "fluency_score": round(fluency_score, 1),
                "pronunciation_accuracy": round(accuracy_score, 1),  # Simplified
                "feedback": feedback,
                "recognized_text": recognized_text,
                "expected_text": expected_text,
                "areas_for_improvement": pronunciation_feedback["issues"],
                "suggestions": suggestions,
                "word_accuracy": pronunciation_feedback["word_accuracy"],
                "reading_level": self._determine_reading_level(overall_score)
            }
            
        except Exception as e:
            logger.error(f"Reading assessment failed: {str(e)}")
            return self._get_fallback_assessment(f"Assessment failed: {str(e)}")
    
    async def _speech_to_text(self, audio_data: bytes, language: str) -> Optional[str]:
        """Convert speech audio to text"""
        try:
            # Save audio data to temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_file_path = temp_file.name
            
            try:
                # Load audio file
                with sr.AudioFile(temp_file_path) as source:
                    audio = self.recognizer.record(source)
                
                # Get language code for speech recognition
                sr_lang = self.sr_languages.get(language, 'en-IN')
                
                # Recognize speech
                text = self.recognizer.recognize_google(audio, language=sr_lang)
                return text.strip()
                
            finally:
                # Clean up temporary file
                os.unlink(temp_file_path)
                
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Speech to text conversion failed: {str(e)}")
            return None
    
    def _calculate_accuracy(self, expected: str, recognized: str) -> float:
        """Calculate reading accuracy based on text comparison"""
        # Normalize texts
        expected_words = self._normalize_text(expected).split()
        recognized_words = self._normalize_text(recognized).split()
        
        if not expected_words:
            return 0.0
        
        # Calculate word-level accuracy using sequence matching
        matcher = difflib.SequenceMatcher(None, expected_words, recognized_words)
        similarity = matcher.ratio()
        
        return similarity * 100
    
    async def _analyze_fluency(self, audio_data: bytes, expected_text: str, language: str) -> float:
        """Analyze reading fluency from audio characteristics"""
        try:
            # Convert audio data to AudioSegment
            audio = AudioSegment.from_file(io.BytesIO(audio_data))
            
            # Calculate basic fluency metrics
            duration_seconds = len(audio) / 1000.0
            word_count = len(expected_text.split())
            
            # Calculate words per minute
            if duration_seconds > 0:
                wpm = (word_count / duration_seconds) * 60
            else:
                wpm = 0
            
            # Ideal WPM ranges by grade level (approximate)
            ideal_wpm_ranges = {
                1: (30, 60), 2: (50, 80), 3: (70, 100),
                4: (90, 120), 5: (110, 140), 6: (130, 160)
            }
            
            # Use grade 3 as default
            min_wpm, max_wpm = ideal_wpm_ranges.get(3, (70, 100))
            
            # Score based on WPM (simplified fluency assessment)
            if min_wpm <= wpm <= max_wpm:
                fluency_score = 90 + (10 * (1 - abs(wpm - (min_wpm + max_wpm) / 2) / ((max_wpm - min_wpm) / 2)))
            elif wpm < min_wpm:
                fluency_score = max(50, 90 * (wpm / min_wpm))
            else:  # wpm > max_wpm
                fluency_score = max(70, 90 - (wpm - max_wpm) / 2)
            
            return min(100, max(0, fluency_score))
            
        except Exception as e:
            logger.error(f"Fluency analysis failed: {str(e)}")
            return 75.0  # Default score
    
    def _analyze_pronunciation(self, expected: str, recognized: str) -> Dict[str, Any]:
        """Analyze pronunciation issues"""
        expected_words = self._normalize_text(expected).split()
        recognized_words = self._normalize_text(recognized).split()
        
        issues = []
        word_accuracy = {}
        
        # Compare words for pronunciation issues
        matcher = difflib.SequenceMatcher(None, expected_words, recognized_words)
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'replace':
                # Word substitution - possible pronunciation issue
                for k in range(min(i2-i1, j2-j1)):
                    expected_word = expected_words[i1+k] if i1+k < len(expected_words) else ""
                    recognized_word = recognized_words[j1+k] if j1+k < len(recognized_words) else ""
                    if expected_word and recognized_word:
                        issues.append(f"'{expected_word}' pronounced as '{recognized_word}'")
                        word_accuracy[expected_word] = 0
            elif tag == 'delete':
                # Missing words
                for k in range(i1, i2):
                    if k < len(expected_words):
                        issues.append(f"Missing word: '{expected_words[k]}'")
                        word_accuracy[expected_words[k]] = 0
            elif tag == 'equal':
                # Correct words
                for k in range(i1, i2):
                    if k < len(expected_words):
                        word_accuracy[expected_words[k]] = 1
        
        return {
            "issues": issues[:5],  # Limit to top 5 issues
            "word_accuracy": word_accuracy
        }
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison"""
        # Convert to lowercase and remove punctuation
        text = re.sub(r'[^\w\s]', '', text.lower())
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
    
    def _generate_reading_feedback(
        self, 
        overall_score: float, 
        accuracy_score: float, 
        fluency_score: float, 
        grade_level: Optional[int], 
        language: str
    ) -> str:
        """Generate appropriate feedback based on scores"""
        
        feedback_templates = {
            'en': {
                'excellent': "Excellent reading! You read clearly and accurately.",
                'good': "Good reading! Keep practicing to improve further.",
                'fair': "Fair reading. Focus on pronunciation and reading speed.",
                'needs_improvement': "Keep practicing! Reading will get easier with time."
            },
            'hi': {
                'excellent': "बहुत अच्छा पढ़ना! आपने स्पष्ट और सही तरीके से पढ़ा।",
                'good': "अच्छा पढ़ना! और सुधार के लिए अभ्यास करते रहें।",
                'fair': "ठीक-ठाक पढ़ना। उच्चारण और गति पर ध्यान दें।",
                'needs_improvement': "अभ्यास करते रहें! समय के साथ पढ़ना आसान हो जाएगा।"
            }
        }
        
        lang_feedback = feedback_templates.get(language, feedback_templates['en'])
        
        if overall_score >= 85:
            return lang_feedback['excellent']
        elif overall_score >= 70:
            return lang_feedback['good']
        elif overall_score >= 55:
            return lang_feedback['fair']
        else:
            return lang_feedback['needs_improvement']
    
    def _get_improvement_suggestions(
        self, 
        accuracy_score: float, 
        fluency_score: float, 
        pronunciation_feedback: Dict, 
        language: str
    ) -> List[str]:
        """Generate improvement suggestions"""
        
        suggestions = []
        
        if accuracy_score < 70:
            suggestions.append("Practice reading the same text multiple times")
            suggestions.append("Focus on difficult words separately")
        
        if fluency_score < 70:
            suggestions.append("Practice reading aloud daily for 10-15 minutes")
            suggestions.append("Start with shorter sentences and gradually increase length")
        
        if len(pronunciation_feedback['issues']) > 2:
            suggestions.append("Work on pronunciation of specific words")
            suggestions.append("Listen to audio recordings of correct pronunciation")
        
        # Add language-specific suggestions
        if language == 'hi':
            suggestions.append("मात्राओं पर विशेष ध्यान दें")
        elif language in ['ta', 'te', 'kn', 'ml']:
            suggestions.append("Practice reading with proper intonation")
        
        return suggestions[:4]  # Limit to 4 suggestions
    
    def _determine_reading_level(self, score: float) -> str:
        """Determine reading level based on overall score"""
        if score >= 90:
            return "Advanced"
        elif score >= 75:
            return "Proficient"
        elif score >= 60:
            return "Developing"
        else:
            return "Beginning"
    
    def _get_fallback_assessment(self, error_message: str) -> Dict[str, Any]:
        """Provide fallback assessment when processing fails"""
        return {
            "status": "partial_success",
            "overall_score": 0.0,
            "accuracy_score": 0.0,
            "fluency_score": 0.0,
            "pronunciation_accuracy": 0.0,
            "feedback": "Unable to assess reading. Please try again with clearer audio.",
            "recognized_text": "",
            "expected_text": "",
            "areas_for_improvement": ["Audio quality", "Clear pronunciation"],
            "suggestions": [
                "Ensure quiet environment for recording",
                "Speak clearly and at moderate pace",
                "Check microphone settings"
            ],
            "word_accuracy": {},
            "reading_level": "Unknown",
            "error": error_message
        }
    
    def get_supported_voices(self) -> Dict[str, List[str]]:
        """Get available voice options for text-to-speech"""
        supported_languages = ['en', 'hi', 'mr', 'gu', 'ta', 'te', 'kn', 'ml', 'bn', 'pa', 'or', 'as']

        return {
            "voices": [
                {
                    "language": lang_code,
                    "language_name": self.language_service.get_language_name(lang_code) if hasattr(self.language_service, 'get_language_name') else lang_code.upper(),
                    "voices": ["default"],  # gTTS only provides default voice
                    "supported": lang_code in self.tts_languages
                }
                for lang_code in supported_languages
            ]
        }
