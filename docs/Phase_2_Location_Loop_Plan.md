# Phase 2 - Location Loop & Accessible Browser (v0.2.0-dev)

**Status:** Implemented in the local browser prototype (verified locally; pending commit/CI)  
**Depends on:** v0.1.2 playable CLI + browser prototype  
**Why now:** The Unity client (S0/S2) is still blocked locally because Unity is not installed. The same location-first UX, proximity rules, and accessibility work can be de-risked in the current browser prototype now, then ported to Unity.

## Goal

Turn the local browser prototype into a location-first vertical slice:

1. Real browser geolocation with a graceful fallback.
2. A schematic city map with keyboard-accessible echo pins and a text location list.
3. Visible keyboard focus, skip navigation, and screen-reader status updates.
4. Server-side proximity enforcement with integration tests.

## Scope

### In scope

- `GET /api/state` exposes map-ready location data (coordinates, radius, linked echoes).
- Browser "Use my location" flow using `navigator.geolocation`, showing accuracy and distance.
- Map view with pins, player marker, and an accessible location list.
- Archive view and working Inbox / Map / Archive navigation.
- Keyboard navigation for the echo list, visible focus states, skip link, `aria-live` toast.
- Demo visit fallback remains available when geolocation is denied or unavailable.
- Pytest integration tests for state/map data, proximity rejection, and visit -> respond flow.

### Out of scope (next phases)

- Unity 2022 LTS project and native Android/iOS location services.
- AR Foundation reveal and camera permissions.
- Real map tiles, routing, or external map providers.
- Backend sync, accounts, purchases, or telemetry.
- Full 15-echo Act I content expansion.

## Acceptance criteria

- [x] `/api/state` returns all five pilot locations with coordinates, radius, and linked echo IDs.
- [x] A visit within the radius unlocks the echo; a visit outside the radius returns a clear 400 response with distance.
- [x] Visit unlock followed by a response updates completed echoes, tokens, and ending summary.
- [x] Map pins are real buttons; every location is also reachable from a keyboard-friendly text list.
- [x] Inbox, Map, and Archive screens are selectable by keyboard, with visible focus.
- [x] Geolocation permission denial or timeout shows a readable error and keeps the demo fallback.
- [x] `pytest`, content validation, `sync_status.py --check`, and JS syntax checks pass.

## Verification (local)

- `py -m pytest -q`: all tests pass, including `tests/test_server.py` API and proximity cases.
- `py tools/validate_content.py content/city-packs/pilot-city`: OK (5 echoes / 5 locations).
- `py tools/sync_status.py --check`: README and landing page counts match collected tests and pack totals.
- `node --check src/echoes_cli/web/app.js`: syntax OK.
- Browser smoke test on `http://127.0.0.1:8765`: Map renders 5 pins and 5 list items; denied geolocation shows the fallback message; simulated GPS fix near Broken Clock Tower allows **Unlock with my GPS**, then respond updates stats to 1 completed / 1 token / `reconciliation`.

## Test plan

| Layer | Check |
| --- | --- |
| Domain | Existing scheduler/unlock/tone/save tests remain green |
| HTTP integration | New `tests/test_server.py`: state/map payload, far/near visit, visit -> respond |
| Static UI | Shell includes skip link, live status region, and map navigation; `node --check app.js` |
| Manual | Browser prototype: use geolocation, select pins, keyboard through echo list, reset save |
| CI | Tests + content validation + docs status sync + console smoke test |

## Risks / mitigations

- **Permission denied / poor accuracy:** show accuracy and errors; keep demo visit; server remains authoritative.
- **Schematic map projection is approximate:** label it as schematic; provide a text location list for accessibility and clarity.
- **No native device testing yet:** keep location logic behind the same core proximity rules that the Unity client will use.
- **Scope creep into AR:** explicitly defer AR and Unity to later phases.

## Follow-on phase

Port the validated location loop to Unity 2022 LTS + AR Foundation (S0/S2), using `ILocationProvider` adapters and the existing content pack.
