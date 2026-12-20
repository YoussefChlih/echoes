from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .models import Tone


@dataclass(slots=True)
class EndingResult:
    ending_id: str
    dominant_tone: Tone | None
    summary: str


ENDING_SUMMARIES = {
    "reconciliation": "You led with care, allowing the past to be understood rather than weaponized.",
    "exposure": "You pushed for truth, bringing hidden harm into the open.",
    "preservation": "You kept distance, preserving memory without forcing closure.",
    "release_mixed": "You balanced care and distance, choosing to let the past rest.",
    "truth_mixed": "You balanced care and confrontation, seeking truth without cruelty.",
    "secret_last_message": "You collected every token and uncovered Mara's final message.",
}


def evaluate_tone(tone_history: list[Tone]) -> Tone | None:
    if not tone_history:
        return None
    counts = Counter(tone_history)
    # Deterministic tie-break: comfort > confront > silence by narrative default.
    ordered = [Tone.COMFORT, Tone.CONFRONT, Tone.SILENCE]
    max_count = max(counts.values())
    winners = [t for t in ordered if counts.get(t, 0) == max_count]
    if len(winners) == 1:
        return winners[0]
    # Mixed outcomes are represented in evaluate_ending; return most prominent for display.
    return winners[0]


def evaluate_ending(tone_history: list[Tone], *, all_tokens: bool = False) -> EndingResult:
    if all_tokens:
        return EndingResult("secret_last_message", evaluate_tone(tone_history), ENDING_SUMMARIES["secret_last_message"])

    counts = Counter(tone_history)
    comfort = counts.get(Tone.COMFORT, 0)
    confront = counts.get(Tone.CONFRONT, 0)
    silence = counts.get(Tone.SILENCE, 0)
    total = comfort + confront + silence
    if total == 0:
        return EndingResult("preservation", None, ENDING_SUMMARIES["preservation"])

    dominant = evaluate_tone(tone_history)
    # Mixed variants only when tones are near-balanced.
    if comfort > 0 and confront > 0 and silence == 0 and comfort == confront:
        return EndingResult("truth_mixed", dominant, ENDING_SUMMARIES["truth_mixed"])
    if comfort > 0 and silence > 0 and confront == 0 and comfort == silence:
        return EndingResult("release_mixed", dominant, ENDING_SUMMARIES["release_mixed"])

    if dominant == Tone.COMFORT:
        return EndingResult("reconciliation", dominant, ENDING_SUMMARIES["reconciliation"])
    if dominant == Tone.CONFRONT:
        return EndingResult("exposure", dominant, ENDING_SUMMARIES["exposure"])
    return EndingResult("preservation", dominant, ENDING_SUMMARIES["preservation"])
