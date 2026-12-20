"""Echoes of Yesterday - reference domain core.

This package contains deterministic, engine-agnostic gameplay logic that can be
ported to Unity C# later.
"""

from .models import Choice, Echo, Location, PlayerState, Tone, UnlockMode
from .scheduler import EchoScheduler
from .tone import EndingResult, evaluate_ending, evaluate_tone
from .progress import ProgressService
from .save import load_state, save_state
from .session import GameSession

__all__ = [
    "Choice",
    "Echo",
    "EndingResult",
    "EchoScheduler",
    "GameSession",
    "Location",
    "PlayerState",
    "ProgressService",
    "Tone",
    "UnlockMode",
    "evaluate_ending",
    "evaluate_tone",
    "load_state",
    "save_state",
]
