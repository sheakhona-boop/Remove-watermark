"""
Application configuration management
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    app_name: str = "WatermarkRemover"
    debug: bool = False
    
    # Upload limits
    max_upload_size: int = 100  # MB
    allowed_extensions: str = "mp4,avi,mov,mkv,flv,wmv"
    max_video_duration: int = 300  # seconds
    
    # Processing parameters
    inpaint_radius: int = 3
    detection_threshold: int = 10
    
    # Storage
    upload_dir: str = "uploads"
    output_dir: str = "outputs"
    cleanup_after_hours: int = 24
    
    # Server
    host: str = "0.0.0.0"
    port: int = int(os.getenv("PORT", "8000"))
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed extensions as a list"""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]
    
    @property
    def max_upload_bytes(self) -> int:
        """Get max upload size in bytes"""
        return self.max_upload_size * 1024 * 1024


# Global settings instance
settings = Settings()

# Create necessary directories
BASE_DIR = Path(__file__).parent.parent
UPLOAD_PATH = BASE_DIR / settings.upload_dir
OUTPUT_PATH = BASE_DIR / settings.output_dir
STATIC_PATH = BASE_DIR / "static"

# Ensure directories exist
UPLOAD_PATH.mkdir(exist_ok=True)
OUTPUT_PATH.mkdir(exist_ok=True)
STATIC_PATH.mkdir(exist_ok=True)
