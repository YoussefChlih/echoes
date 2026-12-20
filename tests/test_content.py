from echoes_core.content import load_city_pack, validate_pack


def test_pilot_pack_valid():
    pack = load_city_pack("content/city-packs/pilot-city")
    errors = validate_pack(pack)
    assert errors == []
    assert len(pack["echoes"]) >= 5
