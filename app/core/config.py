"""
Application configuration settings
"""

import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Sahayak AI Teaching Assistant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # API Keys
    GOOGLE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    # Database
    DATABASE_URL: str = "sqlite:///./sahayak.db"
    
    # File handling
    MAX_FILE_SIZE: int = 10485760  # 10MB
    UPLOAD_DIR: str = "uploads"
    TEMP_DIR: str = "temp"
    
    # Language settings
    DEFAULT_LANGUAGE: str = "en"
    SUPPORTED_LANGUAGES: str = "en,hi,mr,gu,ta,te,kn,ml,bn,pa,or,as"

    # Content generation
    MAX_CONTENT_LENGTH: int = 2000
    DEFAULT_GRADE_LEVELS: str = "1,2,3,4,5,6,7,8,9,10"

    @property
    def supported_languages_list(self) -> List[str]:
        """Get supported languages as a list"""
        return self.SUPPORTED_LANGUAGES.split(",")

    @property
    def default_grade_levels_list(self) -> List[int]:
        """Get default grade levels as a list"""
        return [int(x.strip()) for x in self.DEFAULT_GRADE_LEVELS.split(",")]
    
    # Audio settings
    AUDIO_FORMAT: str = "mp3"
    AUDIO_QUALITY: str = "medium"
    
    # Image processing
    IMAGE_MAX_WIDTH: int = 1920
    IMAGE_MAX_HEIGHT: int = 1080
    IMAGE_QUALITY: int = 85
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Create directories if they don't exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.TEMP_DIR, exist_ok=True)
os.makedirs("app/static", exist_ok=True)
os.makedirs("app/templates", exist_ok=True)
