from datetime import datetime, timedelta, timezone

from echoes_core.content import load_city_pack, parse_locations
from echoes_core.models import PlayerState
from echoes_core.session import GameSession


def make_session():
    pack = load_city_pack("content/city-packs/pilot-city")
    return GameSession(pack, state=PlayerState())


def test_session_visit_respond_saves_progress():
    session = make_session()
    now = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
    echo = session.next_echo()
    loc = session.get_location_for_echo(echo)

    dist = session.unlock_visit(echo.id, player_lat=loc.lat, player_lng=loc.lng)
    assert dist == 0
    session.respond(echo.id, "comfort", now)

    assert session.state.completed_echoes == [echo.id]
    assert session.state.tokens == [echo.id]


def test_session_deduction_gives_no_token():
    session = make_session()
    now = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
    echo = session.next_echo()
    session.unlock_deduction(echo.id)
    session.respond(echo.id, "silence", now)
    assert session.state.tokens == []
    assert session.state.completed_echoes == [echo.id]
