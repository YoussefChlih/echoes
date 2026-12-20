from datetime import datetime, timezone

from echoes_core.models import PlayerState, Tone, UnlockMode
from echoes_core.save import load_state, save_state


def test_save_round_trip(tmp_path):
    state = PlayerState(
        current_day_index=3,
        completed_echoes=["echo_001", "echo_002"],
        unlocked_echoes={"echo_001": UnlockMode.VISIT, "echo_002": UnlockMode.DEDUCTION},
        tone_history=[Tone.COMFORT, Tone.SILENCE],
        flags={"act1_complete_care": True},
        tokens=["echo_001"],
        full_game_unlocked=False,
        last_completed_at=datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc),
        memory_flood_unlocked=False,
    )
    path = tmp_path / "save.json"
    save_state(state, path)
    loaded = load_state(path)

    assert loaded.current_day_index == 3
    assert loaded.completed_echoes == ["echo_001", "echo_002"]
    assert loaded.unlocked_echoes["echo_001"] == UnlockMode.VISIT
    assert loaded.tone_history == [Tone.COMFORT, Tone.SILENCE]
    assert loaded.tokens == ["echo_001"]
    assert loaded.last_completed_at == state.last_completed_at


def test_load_missing_returns_default(tmp_path):
    loaded = load_state(tmp_path / "missing.json")
    assert loaded.save_version == 1
    assert loaded.completed_echoes == []
