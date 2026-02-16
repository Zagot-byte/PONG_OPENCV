#!/usr/bin/env python3
"""
Webcam-Controlled Pong CTF Challenge
=====================================
Control the paddle with your hand's vertical position.
Reach 10 points to win and reveal the flag.

Requirements: opencv-python, mediapipe, pygame

Control flow: Camera → Normalized Signal → Intent → Paddle Movement → Game Engine
"""

import cv2
import pygame

from camera import CameraProcessor
from intent import translate_signal
from engine import GameEngine


def main():
    """Main entry point."""
    camera = CameraProcessor(camera_index=0, smoothing_samples=5)
    engine = GameEngine()
    
    running = True
    camera_enabled = True
    
    try:
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
            
            # Disable camera after win
            if engine.game_won:
                camera_enabled = False
            
            # Camera → Signal → Intent → Engine pipeline
            if camera_enabled:
                hand_signal = camera.process_frame()
                engine.set_hand_feedback(hand_signal.detected, hand_signal.direction)
                paddle_intent = translate_signal(hand_signal)
                engine.apply_paddle_intent(paddle_intent)
            
            # Update and render
            engine.update_ai()
            engine.update_ball()
            engine.render()
            engine.clock.tick(60)
    
    finally:
        camera.release()
        pygame.quit()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
