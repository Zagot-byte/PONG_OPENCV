"""
Camera Input Layer
==================
Handles webcam capture and hand tracking via MediaPipe Tasks API.
Produces normalized signals only - never touches game state.
"""

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from mediapipe import Image, ImageFormat
from collections import deque
from dataclasses import dataclass
import urllib.request
import os


# Model download URL and path
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_PATH = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")


def ensure_model():
    """Download hand landmarker model if not present."""
    if not os.path.exists(MODEL_PATH):
        print("Downloading hand landmarker model...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("Model downloaded.")


@dataclass
class HandSignal:
    """Normalized hand position signal from camera layer."""
    y_normalized: float  # 0.0 (top) to 1.0 (bottom)
    detected: bool       # Whether a hand was detected
    direction: int       # -1 = moving up, 0 = still, 1 = moving down


class CameraProcessor:
    """
    Handles webcam capture and hand tracking via MediaPipe Tasks API.
    Produces normalized signals only - never touches game state.
    """
    
    def __init__(self, camera_index: int = 0, smoothing_samples: int = 3):  # Less smoothing = faster response
        # Ensure model is downloaded
        ensure_model()
        
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        
        # MediaPipe Hand Landmarker setup (new Tasks API)
        base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,  # Track exactly ONE hand
            min_hand_detection_confidence=0.5,   # More sensitive detection
            min_tracking_confidence=0.4          # More sensitive tracking
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        
        # Smoothing buffer for jitter reduction
        self.y_history = deque(maxlen=smoothing_samples)
        self.last_valid_y = 0.5  # Center default
        self.prev_y = 0.5  # For direction detection
        
    def process_frame(self) -> HandSignal:
        """
        Capture and process a single frame.
        Returns a normalized HandSignal - never modifies game state.
        """
        ret, frame = self.cap.read()
        if not ret:
            return HandSignal(y_normalized=self.last_valid_y, detected=False, direction=0)
        
        # Flip for mirror effect
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Convert to MediaPipe Image
        mp_image = Image(image_format=ImageFormat.SRGB, data=rgb_frame)
        
        # Detect hands
        results = self.detector.detect(mp_image)
        
        if results.hand_landmarks and len(results.hand_landmarks) > 0:
            # Extract landmarks from first (only) detected hand
            hand_landmarks = results.hand_landmarks[0]
            
            # Compute average Y position from all landmarks
            y_positions = [lm.y for lm in hand_landmarks]
            avg_y = sum(y_positions) / len(y_positions)
            
            # Add to smoothing buffer
            self.y_history.append(avg_y)
            
            # Moving average for smoothing
            smoothed_y = sum(self.y_history) / len(self.y_history)
            
            # Clamp to 0.0-1.0 range
            smoothed_y = max(0.0, min(1.0, smoothed_y))
            
            # Calculate direction
            diff = smoothed_y - self.prev_y
            if diff < -0.01:        # More sensitive direction detection
                direction = -1  # Moving up
            elif diff > 0.01:
                direction = 1   # Moving down
            else:
                direction = 0   # Still
            
            self.prev_y = smoothed_y
            self.last_valid_y = smoothed_y
            
            return HandSignal(y_normalized=smoothed_y, detected=True, direction=direction)
        
        # No hand detected
        return HandSignal(y_normalized=self.last_valid_y, detected=False, direction=0)
    
    def release(self):
        """Clean up camera resources."""
        self.cap.release()
        self.detector.close()
