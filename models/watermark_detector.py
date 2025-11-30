"""
Watermark detection module using computer vision techniques
"""
import cv2
import numpy as np
from typing import Tuple, Optional


class WatermarkDetector:
    """Detects static watermarks in video frames"""
    
    def __init__(self, threshold: int = 10, sample_frames: int = 30):
        """
        Initialize watermark detector
        
        Args:
            threshold: Sensitivity threshold for detection (lower = more sensitive)
            sample_frames: Number of frames to sample for detection
        """
        self.threshold = threshold
        self.sample_frames = sample_frames
    
    def detect_watermark_mask(self, video_path: str) -> Optional[np.ndarray]:
        """
        Detect watermark position and create a binary mask
        
        Args:
            video_path: Path to input video file
            
        Returns:
            Binary mask where watermark is white (255), None if detection fails
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            return None
        
        # Get video properties
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_indices = np.linspace(0, total_frames - 1, 
                                   min(self.sample_frames, total_frames), 
                                   dtype=int)
        
        frames = []
        
        # Extract sample frames
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                # Convert to grayscale for better detection
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                frames.append(gray)
        
        cap.release()
        
        if len(frames) < 2:
            return None
        
        # Calculate standard deviation across frames
        frames_array = np.array(frames, dtype=np.float32)
        std_dev = np.std(frames_array, axis=0)
        
        # Watermarks are static (low std deviation)
        mask = (std_dev < self.threshold).astype(np.uint8) * 255
        
        # Apply morphological operations to clean the mask
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Find the largest contour (likely the watermark)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        # Create refined mask from largest contour
        refined_mask = np.zeros_like(mask)
        largest_contour = max(contours, key=cv2.contourArea)
        cv2.drawContours(refined_mask, [largest_contour], -1, 255, -1)
        
        # Dilate slightly to ensure full coverage
        kernel_dilate = np.ones((3, 3), np.uint8)
        refined_mask = cv2.dilate(refined_mask, kernel_dilate, iterations=2)
        
        return refined_mask
    
    def get_watermark_region(self, mask: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        """
        Get bounding box of watermark region
        
        Args:
            mask: Binary watermark mask
            
        Returns:
            Tuple (x, y, w, h) of watermark bounding box, None if not found
        """
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        largest_contour = max(contours, key=cv2.contourArea)
        return cv2.boundingRect(largest_contour)
    
    def visualize_detection(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Create visualization of detected watermark
        
        Args:
            frame: Original video frame
            mask: Watermark mask
            
        Returns:
            Frame with watermark region highlighted
        """
        result = frame.copy()
        
        # Overlay mask in red
        red_overlay = np.zeros_like(result)
        red_overlay[:, :, 2] = mask  # Red channel
        
        result = cv2.addWeighted(result, 1.0, red_overlay, 0.5, 0)
        
        # Draw bounding box
        region = self.get_watermark_region(mask)
        if region:
            x, y, w, h = region
            cv2.rectangle(result, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(result, "Watermark Detected", (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return result
