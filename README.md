# Echoes of Yesterday

**A location-based narrative mystery where your city holds someone else's memories.**

[![CI](https://github.com/ambujbansal/echoes/actions/workflows/ci.yml/badge.svg)](https://github.com/ambujbansal/echoes/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

![Echoes of Yesterday - location-based narrative mystery](docs/social_preview.png)

You inherit an old phone that still receives messages from 1998 — echoes from a woman named Mara, tied to real places around you. Visit the location to unlock the full memory, or solve it through deduction. Every response you choose (comfort, confront, or silence) shapes how the story ends.

> **Status:** playable local prototype (CLI + browser). Core game logic is tested and content-driven; Unity mobile client is the next build target.

## Quickstart

**Requirements:** Python 3.10+ (no external dependencies)

> **Windows:** use the `py` commands below. **macOS / Linux:** use `python3` instead of `py`.

```powershell
git clone https://github.com/ambujbansal/echoes.git
cd echoes
py play.py list
```

Example output:

```text
[ ] 01 echo_001 - The Broken Clock (available)
[~] 02 echo_002 - Cinema Lights (locked_time)
[~] 03 echo_003 - Bridge Steps (locked_time)
[~] 04 echo_004 - The Last Train (locked_time)
[~] 05 echo_005 - The Bench (locked_time)
---
tokens=0 completed=0 ending=preservation
```

Play an echo:

```powershell
py play.py open echo_001
py play.py visit echo_001
py play.py respond echo_001 comfort
```

Run the local browser prototype (saves progress to `.local/save.json`):

```powershell
py serve.py --port 8765
# open http://127.0.0.1:8765
```

![Echoes local prototype CLI](docs/demo_cli.png)

## What works now

- **Playable pilot slice:** 5 sample echoes with locations, choices, and memory text.
- **Two unlock paths:** visit (GPS-radius rule in core logic, simulated in prototype) or deduction (no token).
- **Meaningful choices:** comfort / confront / silence tone is recorded and drives ending tendency.
- **Save/resume:** local JSON save with atomic writes and versioned migration support.
- **Two interfaces:** interactive CLI (`play.py`) and local web prototype (`serve.py`).
- **Automated tests:** core rules covered by pytest (13 tests).

## The game (design vision)

- **Core loop:** Receive echo -> Locate -> Unlock -> Respond.
- **Pacing:** One echo per day, 3-20 minute sessions, save after every step.
- **Unlock paths:** GPS visit (< 40m) gives full memory + token; deduction gives standard memory, no token.
- **Endings:** 5 endings shaped by response tone (including a secret ending for all tokens).
- **Mobile target:** Unity 2022 LTS + AR Foundation, with a non-AR fallback. See the full plan in [`docs/Echoes_Agile_Implementation_Plan.md`](docs/Echoes_Agile_Implementation_Plan.md).

## Wireframes

![Wireframe overview](docs/wireframes/00_overview.png)

More: [Inbox](docs/wireframes/01_inbox.png) · [Map](docs/wireframes/02_map.png) · [AR reveal](docs/wireframes/03_ar_reveal.png) · [Response](docs/wireframes/04_echo_response.png) · [Archive](docs/wireframes/05_archive.png) · [Paywall concept](docs/wireframes/06_paywall.png)

## Project structure

```text
src/echoes_core/      # engine-agnostic game rules (scheduler, unlocks, tone/endings, save)
src/echoes_cli/       # CLI + local web prototype
content/              # content schemas and pilot city pack
tools/                # content validation
docs/                 # GDD, brief, agile plan, wireframes
game/                 # Unity client placeholder (planned; see game/README.md)
backend/              # optional cloud functions placeholder (planned; see backend/README.md)
tests/                # pytest suite
```

## Development

```powershell
py -m pytest -q
py tools/validate_content.py content/city-packs/pilot-city
```

On macOS/Linux, replace `py` with `python3`.

The Python core is intentionally deterministic and engine-agnostic so it can be ported to Unity C# for the mobile client.

## Roadmap

- [x] Design docs, wireframes, agile plan
- [x] Content schema + pilot content pack
- [x] Core rules: scheduler, unlocks, tone/endings, save
- [x] Playable local prototype (CLI + browser) — [v0.1.0](https://github.com/ambujbansal/echoes/releases/tag/v0.1.0)
- [ ] Unity project scaffold (Android/iOS)
- [ ] GPS location adapter + map UI
- [ ] AR memory reveal + non-AR fallback
- [ ] Full Act I (15 echoes) vertical slice

## Contributing

Contributions are welcome — especially playtesting feedback, narrative/content ideas, accessibility, and Unity/mobile work.

- Read [CONTRIBUTING.md](CONTRIBUTING.md)
- Look for issues labeled [`good first issue`](https://github.com/ambujbansal/echoes/labels/good%20first%20issue) or [`help wanted`](https://github.com/ambujbansal/echoes/labels/help%20wanted)
- Please follow the [Code of Conduct](CODE_OF_CONDUCT.md)

## License

- Code: [MIT](LICENSE)
- Original content: see [LICENSE-CONTENT](LICENSE-CONTENT)
- Third-party attributions: [ATTRIBUTION.md](ATTRIBUTION.md)
