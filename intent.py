"""
Intent Translation Layer
========================
Translates normalized camera signals to game intents.
Acts as a buffer between camera and game engine.
"""

from dataclasses import dataclass
from camera import HandSignal


@dataclass 
class PaddleIntent:
    """Translated intent for paddle movement."""
    target_y_ratio: float  # Where paddle should be (0.0-1.0)
    should_move: bool      # Whether movement is allowed


def translate_signal(signal: HandSignal) -> PaddleIntent:
    """Convert camera signal to paddle movement intent."""
    if not signal.detected:
        return PaddleIntent(target_y_ratio=0.5, should_move=False)
    
    return PaddleIntent(target_y_ratio=signal.y_normalized, should_move=True)
