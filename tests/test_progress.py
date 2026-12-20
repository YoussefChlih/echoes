from datetime import datetime, timedelta, timezone

import pytest

from echoes_core.models import Choice, Echo, PlayerState, Tone
from echoes_core.progress import ProgressError, ProgressService


def make_echo(day=1):
    return Echo(
        id=f"echo_{day:03d}",
        day_index=day,
        act=1,
        district="Old Quarter",
        location_id="loc1",
        title="Test",
        preview="p",
        full_memory="full",
        standard_memory="std",
        choices=[Choice(id="c1", tone=Tone.COMFORT, text="ok")],
    )


def test_visit_unlock_and_token():
    svc = ProgressService()
    state = PlayerState()
    echo = make_echo(1)
    now = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)

    dist = svc.unlock_by_visit(state, echo, player_lat=0.0, player_lng=0.0, location_lat=0.0, location_lng=0.0)
    assert dist == 0
    svc.complete_echo(state, echo, Tone.COMFORT, now)
    assert echo.id in state.tokens
    assert state.memory_flood_unlocked is False


def test_deduction_no_token_and_paywall():
    svc = ProgressService(free_echo_limit=1)
    state = PlayerState()
    echo2 = make_echo(2)
    now = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)

    svc.unlock_by_deduction(state, echo2)
    with pytest.raises(ProgressError):
        svc.complete_echo(state, echo2, Tone.SILENCE, now)

    state.full_game_unlocked = True
    svc.complete_echo(state, echo2, Tone.SILENCE, now)
    assert echo2.id not in state.tokens


def test_one_per_day_gate():
    svc = ProgressService()
    state = PlayerState()
    e1 = make_echo(1)
    e2 = make_echo(2)
    now = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
    svc.unlock_by_visit(state, e1, player_lat=0, player_lng=0, location_lat=0, location_lng=0)
    svc.complete_echo(state, e1, Tone.COMFORT, now)

    svc.unlock_by_visit(state, e2, player_lat=0, player_lng=0, location_lat=0, location_lng=0)
    with pytest.raises(ProgressError):
        svc.complete_echo(state, e2, Tone.COMFORT, now + timedelta(hours=1))
    svc.complete_echo(state, e2, Tone.COMFORT, now + timedelta(days=1))
    assert len(state.completed_echoes) == 2
