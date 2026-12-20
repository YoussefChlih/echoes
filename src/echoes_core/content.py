from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

from .models import Choice, Echo, Location, Tone


class ContentError(ValueError):
    pass


def resolve_pack_dir(pack_dir: str | Path | None = None) -> Path:
    """Locate the pilot city pack across repo checkouts, editable installs, and wheels.

    Resolution order when no explicit existing path is passed:
    1. ``ECHOES_PACK`` environment variable
    2. ``content/city-packs/pilot-city`` in the current working directory
    3. ``content/city-packs/pilot-city`` relative to the source checkout
    4. ``share/echoes/content/city-packs/pilot-city`` inside the Python prefix
    """
    if pack_dir is not None:
        candidate = Path(pack_dir).expanduser()
        if candidate.exists():
            return candidate
        legacy_default = "content/city-packs/pilot-city"
        normalized = str(pack_dir).replace("\\", "/").rstrip("/")
        if normalized != legacy_default:
            return candidate

    candidates: list[Path] = []
    env_pack = os.environ.get("ECHOES_PACK")
    if env_pack:
        candidates.append(Path(env_pack).expanduser())
    candidates.append(Path.cwd() / "content" / "city-packs" / "pilot-city")
    candidates.append(Path(__file__).resolve().parents[2] / "content" / "city-packs" / "pilot-city")
    candidates.append(Path(sys.prefix) / "share" / "echoes" / "content" / "city-packs" / "pilot-city")
    if sys.prefix != sys.base_prefix:
        candidates.append(Path(sys.base_prefix) / "share" / "echoes" / "content" / "city-packs" / "pilot-city")
    for candidate in candidates:
        if (candidate / "echoes.json").exists() and (candidate / "locations.json").exists():
            return candidate
    return candidates[0]


def load_city_pack(pack_dir: str | Path | None = None) -> dict:
    pack_path = Path(pack_dir)
    echoes_path = pack_path / "echoes.json"
    locations_path = pack_path / "locations.json"
    if not echoes_path.exists() or not locations_path.exists():
        raise ContentError(f"Missing echoes.json or locations.json in {pack_path}")
    echoes = json.loads(echoes_path.read_text(encoding="utf-8"))
    locations = json.loads(locations_path.read_text(encoding="utf-8"))
    return {"echoes": echoes, "locations": locations}


def parse_locations(raw_locations: list[dict]) -> dict[str, Location]:
    locations: dict[str, Location] = {}
    for raw in raw_locations:
        loc = Location(
            id=raw["id"],
            name=raw["name"],
            lat=float(raw["lat"]),
            lng=float(raw["lng"]),
            radius_m=float(raw.get("radius_m", 40)),
        )
        locations[loc.id] = loc
    return locations


def parse_echoes(raw_echoes: list[dict]) -> list[Echo]:
    echoes: list[Echo] = []
    for raw in raw_echoes:
        choices = [
            Choice(
                id=c["id"],
                tone=Tone(c["tone"]),
                text=c["text"],
                flags=c.get("flags", []),
            )
            for c in raw.get("choices", [])
        ]
        echoes.append(
            Echo(
                id=raw["id"],
                day_index=int(raw["day_index"]),
                act=int(raw["act"]),
                district=raw["district"],
                location_id=raw["location_id"],
                title=raw["title"],
                preview=raw["preview"],
                full_memory=raw.get("full_memory", raw["preview"]),
                standard_memory=raw.get("standard_memory", raw["preview"]),
                choices=choices,
            )
        )
    return sorted(echoes, key=lambda e: e.day_index)


def validate_pack(pack: dict) -> list[str]:
    errors: list[str] = []
    raw_locations = pack.get("locations", [])
    raw_echoes = pack.get("echoes", [])
    loc_ids = set()
    for loc in raw_locations:
        if loc.get("id") in loc_ids:
            errors.append(f"Duplicate location id: {loc.get('id')}")
        loc_ids.add(loc.get("id"))
        if not (-90 <= float(loc.get("lat", 999)) <= 90):
            errors.append(f"Invalid lat for location {loc.get('id')}")
        if not (-180 <= float(loc.get("lng", 999)) <= 180):
            errors.append(f"Invalid lng for location {loc.get('id')}")
        if float(loc.get("radius_m", 40)) <= 0:
            errors.append(f"Invalid radius_m for location {loc.get('id')}")

    echo_ids = set()
    days = set()
    for echo in raw_echoes:
        eid = echo.get("id")
        if eid in echo_ids:
            errors.append(f"Duplicate echo id: {eid}")
        echo_ids.add(eid)
        day = echo.get("day_index")
        if day in days:
            errors.append(f"Duplicate day_index: {day}")
        days.add(day)
        if echo.get("location_id") not in loc_ids:
            errors.append(f"Echo {eid} references unknown location {echo.get('location_id')}")
        choices = echo.get("choices", [])
        tones = {c.get("tone") for c in choices}
        if tones != {"comfort", "confront", "silence"}:
            errors.append(f"Echo {eid} must have comfort/confront/silence choices; got {sorted(tones)}")
    return errors


def export_pack_template(pack: dict) -> str:
    return json.dumps(pack, indent=2, ensure_ascii=False)
