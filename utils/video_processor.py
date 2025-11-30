"""
Video processing utilities
"""
import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Optional, Callable
import logging
from moviepy.editor import VideoFileClip, AudioFileClip
import tempfile

logger = logging.getLogger(__name__)


class VideoProcessor:
    """Handle video loading, processing, and encoding"""
    
    def __init__(self):
        self.temp_files = []
    
    def get_video_info(self, video_path: str) -> dict:
        """
        Get video metadata
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video information
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        info = {
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / cap.get(cv2.CAP_PROP_FPS)
        }
        
        cap.release()
        return info
    
    def validate_video(self, video_path: str, max_duration: int = 300) -> Tuple[bool, str]:
        """
        Validate video file
        
        Args:
            video_path: Path to video
            max_duration: Maximum allowed duration in seconds
            
        Returns:
            Tuple (is_valid, error_message)
        """
        try:
            info = self.get_video_info(video_path)
            
            if info['duration'] > max_duration:
                return False, f"Video too long. Max {max_duration}s, got {info['duration']:.1f}s"
            
            if info['frame_count'] < 10:
                return False, "Video too short"
            
            return True, "Valid"
            
        except Exception as e:
            return False, str(e)
    
    def process_video(self, 
                     input_path: str,
                     output_path: str,
                     frame_processor: Callable,
                     progress_callback: Optional[Callable] = None) -> bool:
        """
        Process video frame by frame
        
        Args:
            input_path: Input video path
            output_path: Output video path
            frame_processor: Function to process each frame
            progress_callback: Optional callback for progress updates
            
        Returns:
            True if successful
        """
        cap = cv2.VideoCapture(input_path)
        
        if not cap.isOpened():
            logger.error(f"Cannot open video: {input_path}")
            return False
        
        # Get video properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Create temporary file for video without audio
        temp_video = tempfile.NamedTemporaryFile(suffix='.mp4', delete=False)
        temp_video_path = temp_video.name
        temp_video.close()
        self.temp_files.append(temp_video_path)
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(temp_video_path, fourcc, fps, (width, height))
        
        frame_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                # Process frame
                processed_frame = frame_processor(frame)
                
                # Write frame
                out.write(processed_frame)
                
                frame_count += 1
                
                # Update progress
                if progress_callback and frame_count % 10 == 0:
                    progress = (frame_count / total_frames) * 100
                    progress_callback(progress)
            
            cap.release()
            out.release()
            
            # Add audio back if original had audio
            self._add_audio(input_path, temp_video_path, output_path)
            
            logger.info(f"Processed {frame_count} frames successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            cap.release()
            out.release()
            return False
    
    def _add_audio(self, original_path: str, video_path: str, output_path: str):
        """
        Add audio from original to processed video
        
        Args:
            original_path: Original video with audio
            video_path: Processed video without audio
            output_path: Final output path
        """
        try:
            # Load original video
            original = VideoFileClip(original_path)
            
            # Load processed video
            processed = VideoFileClip(video_path)
            
            # If original has audio, add it to processed
            if original.audio:
                processed = processed.set_audio(original.audio)
            
            # Write final video
            processed.write_videofile(output_path, 
                                     codec='libx264',
                                     audio_codec='aac',
                                     temp_audiofile='temp-audio.m4a',
                                     remove_temp=True,
                                     logger=None)
            
            original.close()
            processed.close()
            
        except Exception as e:
            logger.warning(f"Could not add audio: {str(e)}. Using video without audio.")
            # If audio extraction fails, just copy the video
            import shutil
            shutil.copy(video_path, output_path)
    
    def extract_frames(self, video_path: str, num_frames: int = 10) -> list:
        """
        Extract evenly spaced frames from video
        
        Args:
            video_path: Path to video
            num_frames: Number of frames to extract
            
        Returns:
            List of frames as numpy arrays
        """
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        frames = []
        
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                frames.append(frame)
        
        cap.release()
        return frames
    
    def cleanup(self):
        """Clean up temporary files"""
        import os
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception as e:
                logger.warning(f"Could not delete temp file {temp_file}: {e}")
        
        self.temp_files = []
