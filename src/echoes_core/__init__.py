"""Echoes of Yesterday - reference domain core.

This package contains deterministic, engine-agnostic gameplay logic that can be
ported to Unity C# later.
"""

from .models import Choice, Echo, Location, PlayerState, Tone
from .scheduler import EchoScheduler
from .tone import EndingResult, evaluate_ending, evaluate_tone
from .progress import ProgressService

__all__ = [
    "Choice",
    "Echo",
    "EndingResult",
    "EchoScheduler",
    "Location",
    "PlayerState",
    "ProgressService",
    "Tone",
    "evaluate_ending",
    "evaluate_tone",
]
