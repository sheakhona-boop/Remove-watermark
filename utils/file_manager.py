"""
File management utilities
"""
import os
import uuid
from pathlib import Path
from datetime import datetime, timedelta
import logging
import aiofiles
from fastapi import UploadFile

logger = logging.getLogger(__name__)


class FileManager:
    """Manage file uploads, storage, and cleanup"""
    
    def __init__(self, upload_dir: str, output_dir: str):
        self.upload_dir = Path(upload_dir)
        self.output_dir = Path(output_dir)
        
        # Create directories
        self.upload_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_task_id(self) -> str:
        """Generate unique task ID"""
        return str(uuid.uuid4())
    
    async def save_upload(self, file: UploadFile, task_id: str) -> Path:
        """
        Save uploaded file
        
        Args:
            file: Uploaded file
            task_id: Unique task identifier
            
        Returns:
            Path to saved file
        """
        # Get file extension
        ext = Path(file.filename).suffix
        
        # Create unique filename
        filename = f"{task_id}_input{ext}"
        file_path = self.upload_dir / filename
        
        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        logger.info(f"Saved upload: {file_path}")
        return file_path
    
    def get_output_path(self, task_id: str, extension: str = ".mp4") -> Path:
        """
        Get output file path for task
        
        Args:
            task_id: Task identifier
            extension: File extension
            
        Returns:
            Output file path
        """
        filename = f"{task_id}_output{extension}"
        return self.output_dir / filename
    
    def file_exists(self, file_path: Path) -> bool:
        """Check if file exists"""
        return file_path.exists()
    
    def get_file_size(self, file_path: Path) -> int:
        """Get file size in bytes"""
        if file_path.exists():
            return file_path.stat().st_size
        return 0
    
    def delete_file(self, file_path: Path):
        """Delete a file safely"""
        try:
            if file_path.exists():
                file_path.unlink()
                logger.info(f"Deleted file: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {e}")
    
    def cleanup_old_files(self, hours: int = 24):
        """
        Delete files older than specified hours
        
        Args:
            hours: Age threshold in hours
        """
        threshold = datetime.now() - timedelta(hours=hours)
        
        for directory in [self.upload_dir, self.output_dir]:
            for file_path in directory.iterdir():
                if file_path.is_file():
                    modified_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                    
                    if modified_time < threshold:
                        self.delete_file(file_path)
        
        logger.info(f"Cleaned up files older than {hours} hours")
    
    def get_storage_info(self) -> dict:
        """Get storage usage information"""
        upload_size = sum(f.stat().st_size for f in self.upload_dir.iterdir() if f.is_file())
        output_size = sum(f.stat().st_size for f in self.output_dir.iterdir() if f.is_file())
        
        return {
            'upload_dir': str(self.upload_dir),
            'output_dir': str(self.output_dir),
            'upload_size_mb': upload_size / (1024 * 1024),
            'output_size_mb': output_size / (1024 * 1024),
            'total_size_mb': (upload_size + output_size) / (1024 * 1024)
        }
    
    def validate_extension(self, filename: str, allowed_extensions: list) -> bool:
        """
        Validate file extension
        
        Args:
            filename: Name of file
            allowed_extensions: List of allowed extensions
            
        Returns:
            True if extension is allowed
        """
        ext = Path(filename).suffix.lower().lstrip('.')
        return ext in allowed_extensions
