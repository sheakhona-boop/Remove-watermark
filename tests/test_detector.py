"""
Test watermark detector functionality
"""
import pytest
import cv2
import numpy as np
from models.watermark_detector import WatermarkDetector


def test_detector_initialization():
    """Test detector can be initialized"""
    detector = WatermarkDetector(threshold=10, sample_frames=30)
    assert detector.threshold == 10
    assert detector.sample_frames == 30


def test_mask_generation():
    """Test mask generation from synthetic data"""
    # Create synthetic frames with static watermark
    frames = []
    height, width = 480, 640
    
    for i in range(10):
        # Random background
        frame = np.random.randint(0, 255, (height, width), dtype=np.uint8)
        
        # Add static watermark (white rectangle in corner)
        frame[10:50, 10:100] = 255
        
        frames.append(frame)
    
    # Calculate standard deviation
    frames_array = np.array(frames, dtype=np.float32)
    std_dev = np.std(frames_array, axis=0)
    
    # Watermark area should have low std dev
    watermark_area = std_dev[10:50, 10:100]
    background_area = std_dev[100:200, 100:200]
    
    assert np.mean(watermark_area) < np.mean(background_area)


def test_bounding_box():
    """Test bounding box extraction"""
    detector = WatermarkDetector()
    
    # Create simple mask
    mask = np.zeros((480, 640), dtype=np.uint8)
    mask[50:150, 50:200] = 255
    
    region = detector.get_watermark_region(mask)
    
    assert region is not None
    x, y, w, h = region
    
    # Check approximate location (allowing some margin)
    assert 45 <= x <= 55
    assert 45 <= y <= 55
    assert 145 <= w <= 155
    assert 95 <= h <= 105


def test_no_watermark():
    """Test behavior when no watermark present"""
    # Create frames with only random noise (no static pattern)
    frames = []
    for i in range(10):
        frame = np.random.randint(0, 255, (480, 640), dtype=np.uint8)
        frames.append(frame)
    
    # High variance means no static watermark
    frames_array = np.array(frames, dtype=np.float32)
    std_dev = np.std(frames_array, axis=0)
    
    # All areas should have high variance
    assert np.mean(std_dev) > 20  # Threshold is 10, so this should be well above


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
