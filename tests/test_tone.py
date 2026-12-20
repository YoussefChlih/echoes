from echoes_core.models import Tone
from echoes_core.tone import evaluate_ending


def test_reconciliation_dominant():
    res = evaluate_ending([Tone.COMFORT, Tone.COMFORT, Tone.SILENCE])
    assert res.ending_id == "reconciliation"


def test_secret_requires_all_tokens():
    res = evaluate_ending([Tone.SILENCE, Tone.SILENCE], all_tokens=True)
    assert res.ending_id == "secret_last_message"


def test_mixed_truth():
    res = evaluate_ending([Tone.COMFORT, Tone.CONFRONT])
    assert res.ending_id == "truth_mixed"
