from __future__ import annotations

from datetime import datetime, timedelta, timezone

from echoes_core.content import load_city_pack, parse_echoes, parse_locations, resolve_pack_dir, validate_pack
from echoes_core.models import PlayerState, Tone
from echoes_core.progress import ProgressService


def run_demo() -> None:
    pack = load_city_pack(resolve_pack_dir())
    errors = validate_pack(pack)
    if errors:
        raise SystemExit("Content invalid:\n" + "\n".join(errors))

    locations = parse_locations(pack["locations"])
    echoes = parse_echoes(pack["echoes"])
    state = PlayerState()
    svc = ProgressService()

    now = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
    print("Echoes of Yesterday - CLI demo")
    print(f"Loaded {len(echoes)} echoes, {len(locations)} locations")

    # Simulate first 3 echoes for a quick working demo.
    for echo in echoes[:3]:
        loc = locations[echo.location_id]
        dist = svc.unlock_by_visit(
            state,
            echo,
            player_lat=loc.lat,
            player_lng=loc.lng,
            location_lat=loc.lat,
            location_lng=loc.lng,
        )
        choice = echo.choices[0]  # comfort in sample data
        svc.complete_echo(state, echo, choice.tone, now)
        print(f"Completed {echo.id} ({echo.title}) via visit, dist={dist:.1f}m, tone={choice.tone.value}")
        now += timedelta(days=1)

    ending = svc.ending(state)
    print("---")
    print(f"Tokens: {len(state.tokens)} | Completed: {len(state.completed_echoes)}")
    print(f"Current ending tendency: {ending.ending_id} - {ending.summary}")


if __name__ == "__main__":
    run_demo()
