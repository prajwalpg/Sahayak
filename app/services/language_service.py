"""
Language processing and translation service
"""

from typing import Dict, List, Optional
import logging
from langdetect import detect
from googletrans import Translator
from app.core.config import settings

logger = logging.getLogger(__name__)


class LanguageService:
    """Service for language detection and translation"""
    
    def __init__(self):
        """Initialize the language service"""
        self.translator = Translator()
        self.supported_languages = {
            'en': 'English',
            'hi': 'Hindi',
            'mr': 'Marathi', 
            'gu': 'Gujarati',
            'ta': 'Tamil',
            'te': 'Telugu',
            'kn': 'Kannada',
            'ml': 'Malayalam',
            'bn': 'Bengali',
            'pa': 'Punjabi',
            'or': 'Odia',
            'as': 'Assamese'
        }
    
    def detect_language(self, text: str) -> str:
        """
        Detect language of input text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Language code
        """
        try:
            detected = detect(text)
            if detected in self.supported_languages:
                return detected
            return 'en'  # Default to English
        except Exception as e:
            logger.error(f"Language detection failed: {str(e)}")
            return 'en'
    
    def translate_text(self, text: str, target_language: str, source_language: str = None) -> str:
        """
        Translate text to target language
        
        Args:
            text: Text to translate
            target_language: Target language code
            source_language: Source language code (auto-detect if None)
            
        Returns:
            Translated text
        """
        try:
            if not source_language:
                source_language = self.detect_language(text)
            
            if source_language == target_language:
                return text
            
            result = self.translator.translate(
                text, 
                src=source_language, 
                dest=target_language
            )
            return result.text
            
        except Exception as e:
            logger.error(f"Translation failed: {str(e)}")
            return text  # Return original text if translation fails
    
    def get_supported_languages(self) -> List[Dict[str, str]]:
        """
        Get list of supported languages
        
        Returns:
            List of language dictionaries with code and name
        """
        return [
            {"code": code, "name": name}
            for code, name in self.supported_languages.items()
        ]
    
    def is_supported_language(self, language_code: str) -> bool:
        """
        Check if language is supported
        
        Args:
            language_code: Language code to check
            
        Returns:
            True if supported, False otherwise
        """
        return language_code in self.supported_languages
    
    def get_language_name(self, language_code: str) -> str:
        """
        Get language name from code
        
        Args:
            language_code: Language code
            
        Returns:
            Language name
        """
        return self.supported_languages.get(language_code, language_code)
    
    def transliterate_text(self, text: str, target_script: str) -> str:
        """
        Transliterate text to target script (for Indian languages)
        
        Args:
            text: Text to transliterate
            target_script: Target script (devanagari, tamil, etc.)
            
        Returns:
            Transliterated text
        """
        try:
            # TODO: Implement transliteration using indic-transliteration
            # This will be enhanced in the Multi-language Support System task
            return text
        except Exception as e:
            logger.error(f"Transliteration failed: {str(e)}")
            return text
    
    def get_regional_context(self, language_code: str) -> Dict[str, List[str]]:
        """
        Get regional context for content generation
        
        Args:
            language_code: Language code
            
        Returns:
            Dictionary with regional context information
        """
        regional_contexts = {
            'hi': {
                'festivals': ['Diwali', 'Holi', 'Dussehra', 'Karva Chauth'],
                'foods': ['Roti', 'Dal', 'Sabzi', 'Chawal'],
                'animals': ['Gau', 'Bakri', 'Murgi', 'Bhains'],
                'crops': ['Gehun', 'Chawal', 'Makka', 'Bajra']
            },
            'mr': {
                'festivals': ['Ganpati', 'Gudi Padwa', 'Navratri', 'Diwali'],
                'foods': ['Bhakri', 'Dal', 'Bhaji', 'Bhat'],
                'animals': ['Gaay', 'Bakri', 'Kombdi', 'Mhais'],
                'crops': ['Gahu', 'Bhat', 'Makka', 'Tur']
            },
            'gu': {
                'festivals': ['Navratri', 'Diwali', 'Uttarayan', 'Janmashtami'],
                'foods': ['Rotli', 'Dal', 'Shaak', 'Bhat'],
                'animals': ['Gai', 'Bakri', 'Kukdi', 'Bhains'],
                'crops': ['Ghau', 'Bhat', 'Makkai', 'Bajri']
            },
            'ta': {
                'festivals': ['Pongal', 'Diwali', 'Navaratri', 'Karthigai'],
                'foods': ['Arisi', 'Sambar', 'Rasam', 'Kootu'],
                'animals': ['Pasu', 'Aadu', 'Kozhi', 'Erumai'],
                'crops': ['Arisi', 'Ragi', 'Cholam', 'Kambu']
            },
            'te': {
                'festivals': ['Ugadi', 'Diwali', 'Dasara', 'Sankranti'],
                'foods': ['Annam', 'Pappu', 'Koora', 'Sambar'],
                'animals': ['Aavu', 'Meka', 'Kodi', 'Gorre'],
                'crops': ['Vadlu', 'Biyyam', 'Jonna', 'Sajjalu']
            }
        }
        
        return regional_contexts.get(language_code, {
            'festivals': ['Local festivals'],
            'foods': ['Local foods'],
            'animals': ['Local animals'],
            'crops': ['Local crops']
        })
