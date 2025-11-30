"""
FastAPI application routes
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path
import logging

from app.config import settings
from utils.file_manager import FileManager
from utils.video_processor import VideoProcessor
from models.watermark_detector import WatermarkDetector
from models.watermark_remover import WatermarkRemover

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize components
file_manager = FileManager(settings.upload_dir, settings.output_dir)
video_processor = VideoProcessor()
detector = WatermarkDetector(threshold=settings.detection_threshold)
remover = WatermarkRemover(inpaint_radius=settings.inpaint_radius)

# Task storage (in production, use Redis or database)
tasks = {}


class TaskStatus(BaseModel):
    """Task status response model"""
    task_id: str
    status: str
    progress: float
    message: str
    output_file: str = None


class UploadResponse(BaseModel):
    """Upload response model"""
    task_id: str
    message: str
    filename: str


@router.post("/upload", response_model=UploadResponse)
async def upload_video(file: UploadFile = File(...)):
    """
    Upload video file for processing
    """
    # Validate file extension
    if not file_manager.validate_extension(file.filename, settings.allowed_extensions_list):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(settings.allowed_extensions_list)}"
        )
    
    # Generate task ID
    task_id = file_manager.generate_task_id()
    
    try:
        # Save uploaded file
        file_path = await file_manager.save_upload(file, task_id)
        
        # Validate video
        is_valid, error_msg = video_processor.validate_video(
            str(file_path), 
            settings.max_video_duration
        )
        
        if not is_valid:
            file_manager.delete_file(file_path)
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Initialize task
        tasks[task_id] = {
            'status': 'uploaded',
            'progress': 0,
            'message': 'Video uploaded successfully',
            'input_file': str(file_path),
            'output_file': None
        }
        
        logger.info(f"Task {task_id}: Video uploaded")
        
        return UploadResponse(
            task_id=task_id,
            message="Upload successful",
            filename=file.filename
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail="Upload failed")


@router.post("/process/{task_id}")
async def process_video(task_id: str, background_tasks: BackgroundTasks):
    """
    Start watermark removal processing
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    
    if task['status'] == 'processing':
        return {"message": "Already processing"}
    
    if task['status'] == 'completed':
        return {"message": "Already completed"}
    
    # Start background processing
    background_tasks.add_task(process_task, task_id)
    
    tasks[task_id]['status'] = 'processing'
    tasks[task_id]['message'] = 'Processing started'
    
    return {"message": "Processing started", "task_id": task_id}


@router.get("/status/{task_id}", response_model=TaskStatus)
async def get_status(task_id: str):
    """
    Get processing status
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    
    return TaskStatus(
        task_id=task_id,
        status=task['status'],
        progress=task['progress'],
        message=task['message'],
        output_file=task.get('output_file')
    )


@router.get("/download/{task_id}")
async def download_result(task_id: str):
    """
    Download processed video
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    
    if task['status'] != 'completed':
        raise HTTPException(status_code=400, detail="Processing not completed")
    
    output_file = task.get('output_file')
    
    if not output_file or not Path(output_file).exists():
        raise HTTPException(status_code=404, detail="Output file not found")
    
    return FileResponse(
        output_file,
        media_type='video/mp4',
        filename=f"watermark_removed_{task_id}.mp4"
    )


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Watermark Remover API",
        "version": "1.0.0"
    }


def update_progress(task_id: str, progress: float):
    """Update task progress"""
    if task_id in tasks:
        tasks[task_id]['progress'] = progress


async def process_task(task_id: str):
    """
    Background task to process video
    """
    try:
        task = tasks[task_id]
        input_file = task['input_file']
        
        # Update status
        tasks[task_id]['message'] = 'Detecting watermark...'
        tasks[task_id]['progress'] = 10
        
        # Detect watermark
        logger.info(f"Task {task_id}: Detecting watermark")
        watermark_mask = detector.detect_watermark_mask(input_file)
        
        if watermark_mask is None:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['message'] = 'No watermark detected'
            return
        
        tasks[task_id]['progress'] = 30
        tasks[task_id]['message'] = 'Removing watermark...'
        
        # Get output path
        output_path = file_manager.get_output_path(task_id)
        
        # Process video
        logger.info(f"Task {task_id}: Processing video")
        
        def frame_processor(frame):
            """Process each frame"""
            return remover.remove_watermark(frame, watermark_mask)
        
        def progress_callback(progress):
            """Update progress"""
            # Map 30-90% range for video processing
            actual_progress = 30 + (progress * 0.6)
            update_progress(task_id, actual_progress)
        
        success = video_processor.process_video(
            input_file,
            str(output_path),
            frame_processor,
            progress_callback
        )
        
        if success:
            tasks[task_id]['status'] = 'completed'
            tasks[task_id]['progress'] = 100
            tasks[task_id]['message'] = 'Processing completed'
            tasks[task_id]['output_file'] = str(output_path)
            logger.info(f"Task {task_id}: Completed successfully")
        else:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['message'] = 'Processing failed'
            logger.error(f"Task {task_id}: Processing failed")
        
        # Cleanup temp files
        video_processor.cleanup()
        
    except Exception as e:
        logger.error(f"Task {task_id} error: {str(e)}")
        tasks[task_id]['status'] = 'failed'
        tasks[task_id]['message'] = f'Error: {str(e)}'
