"""
Watermark removal module using inpainting algorithms
"""
import cv2
import numpy as np
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class WatermarkRemover:
    """Removes watermarks from video frames using inpainting"""
    
    def __init__(self, inpaint_radius: int = 3, method: str = "telea"):
        """
        Initialize watermark remover
        
        Args:
            inpaint_radius: Radius of circular neighborhood of each point inpainted
            method: Inpainting method - 'telea' or 'ns' (Navier-Stokes)
        """
        self.inpaint_radius = inpaint_radius
        
        if method.lower() == "telea":
            self.method = cv2.INPAINT_TELEA
        else:
            self.method = cv2.INPAINT_NS
    
    def remove_watermark(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Remove watermark from a single frame
        
        Args:
            frame: Input frame (BGR)
            mask: Binary mask where watermark is white (255)
            
        Returns:
            Frame with watermark removed
        """
        # Ensure mask is single channel and binary
        if len(mask.shape) == 3:
            mask = cv2.cvtColor(mask, cv2.COLOR_BGR2GRAY)
        
        # Resize mask to match frame if needed
        if mask.shape[:2] != frame.shape[:2]:
            mask = cv2.resize(mask, (frame.shape[1], frame.shape[0]))
        
        # Apply inpainting
        result = cv2.inpaint(frame, mask, self.inpaint_radius, self.method)
        
        return result
    
    def process_frame_batch(self, frames: list, mask: np.ndarray) -> list:
        """
        Process multiple frames efficiently
        
        Args:
            frames: List of frames to process
            mask: Watermark mask to apply to all frames
            
        Returns:
            List of processed frames
        """
        processed = []
        
        for frame in frames:
            processed.append(self.remove_watermark(frame, mask))
        
        return processed
    
    def enhance_quality(self, frame: np.ndarray) -> np.ndarray:
        """
        Apply post-processing to enhance video quality
        
        Args:
            frame: Processed frame
            
        Returns:
            Enhanced frame
        """
        # Slight bilateral filter to smooth while preserving edges
        enhanced = cv2.bilateralFilter(frame, 5, 50, 50)
        
        # Enhance sharpness slightly
        kernel = np.array([[-1,-1,-1],
                          [-1, 9,-1],
                          [-1,-1,-1]]) / 9
        enhanced = cv2.filter2D(enhanced, -1, kernel)
        
        return enhanced
    
    def adaptive_inpaint(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Advanced inpainting with adaptive radius based on watermark size
        
        Args:
            frame: Input frame
            mask: Watermark mask
            
        Returns:
            Processed frame with adaptive inpainting
        """
        # Calculate watermark area
        watermark_area = np.sum(mask > 0)
        total_area = mask.shape[0] * mask.shape[1]
        
        # Adjust radius based on watermark size
        if watermark_area / total_area > 0.1:  # Large watermark
            radius = min(self.inpaint_radius + 2, 10)
        else:
            radius = self.inpaint_radius
        
        # Use both methods and blend for better results
        result_telea = cv2.inpaint(frame, mask, radius, cv2.INPAINT_TELEA)
        result_ns = cv2.inpaint(frame, mask, radius, cv2.INPAINT_NS)
        
        # Blend results (50/50)
        result = cv2.addWeighted(result_telea, 0.5, result_ns, 0.5, 0)
        
        return result
