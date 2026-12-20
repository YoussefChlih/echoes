# Echoes of Yesterday

**A location-based narrative mystery where your city holds someone else's memories.**

[![CI](https://github.com/ambujbansal/echoes/actions/workflows/ci.yml/badge.svg)](https://github.com/ambujbansal/echoes/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Latest release](https://img.shields.io/github/v/release/ambujbansal/echoes)](https://github.com/ambujbansal/echoes/releases/latest)

![Echoes of Yesterday - location-based narrative mystery](docs/social_preview.png)

You inherit an old phone that still receives messages from 1998 — echoes from a woman named Mara, tied to real places around you. Visit the location to unlock the full memory, or solve it through deduction. Every response you choose (comfort, confront, or silence) shapes how the story ends.

**Project landing page:** <https://ambujbansal.github.io/echoes/>

> **Status:** playable local prototype (CLI + browser). Core game logic is tested and content-driven; Unity mobile client is the next build target.

## Quickstart

**Requirements:** Python 3.10+ (no external dependencies)

> **Platform note:** Windows uses `py`. On macOS or Linux, use `python3` instead of `py`.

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
```

Then open `http://127.0.0.1:8765`.

### 17-second walkthrough

![Echoes CLI walkthrough: visit echo_001, respond with comfort, and watch tokens, completed echoes, and ending tendency update](docs/demo_walkthrough.gif)

> **Not ready to clone?** [Open the landing page](https://ambujbansal.github.io/echoes/) to inspect the wireframes and walkthrough, or launch the interactive browser prototype locally with `py serve.py --port 8765`.

### Install as console commands (optional)

From inside a clone, install the prototype as an editable package to get `echoes` and `echoes-serve` on your PATH:

```powershell
py -m pip install -e .
echoes list
echoes-serve --port 8765
```

On macOS/Linux use `python3 -m pip install -e .`. Wheels built from this repo bundle the pilot city pack automatically; set `ECHOES_PACK` to point at a custom pack directory.

## What works now

- **Playable pilot slice:** 5 sample echoes with locations, choices, and memory text.
- **Two unlock paths:** visit (GPS-radius rule in core logic, simulated in prototype) or deduction (no token).
- **Meaningful choices:** comfort, confront, or silence is recorded and drives ending tendency.
- **Save/resume:** local JSON save with atomic writes and versioned migration support.
- **Two interfaces:** interactive CLI (`play.py`) and local web prototype (`serve.py`).
- **Scriptable output:** `py play.py list --json` (or `echoes list --json`) prints echo status and summary as JSON for tooling.
- **Automated tests:** core rules and CLI output covered by pytest (17 tests).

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
src/echoes_cli/       # CLI, local web server, and browser UI assets
content/              # content schemas and pilot city pack
tools/                # content validation and demo/social asset generators
docs/                 # GDD, brief, agile plan, wireframes, GitHub Pages landing page
game/                 # planned Unity client placeholder (see game/README.md)
backend/              # planned optional backend placeholder (see backend/README.md)
tests/                # pytest suite
```

The [`game/`](game/README.md) and [`backend/`](backend/README.md) folders currently contain scoped README placeholders, not buildable apps.

## Development

```powershell
py -m pytest -q
py tools/validate_content.py content/city-packs/pilot-city
```

On macOS or Linux, replace `py` with `python3`. The asset generators in `tools/` need Pillow (`py -m pip install -r requirements-dev.txt`).

The Python core is intentionally deterministic and engine-agnostic so it can be ported to Unity C# for the mobile client.

## Roadmap

- [x] Design docs, wireframes, agile plan
- [x] Content schema + pilot content pack
- [x] Core rules: scheduler, unlocks, tone/endings, save
- [x] Playable local prototype (CLI + browser)
- [x] v0.1.0 Playable Pilot Slice release
- [x] v0.1.1 landing page, walkthrough GIF, and installable package
- [x] v0.1.2 `--json` list mode (community PR #6) and contributor docs
- [ ] Unity project scaffold (Android/iOS)
- [ ] GPS location adapter + map UI
- [ ] AR memory reveal + non-AR fallback
- [ ] Full Act I (15 echoes) vertical slice

## Contributing

Contributions are welcome — especially playtesting feedback, narrative/content ideas, accessibility, and Unity/mobile work.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup and licensing details.
- Join [Discussions](https://github.com/ambujbansal/echoes/discussions) for roadmap conversations and questions.
- Look for issues labeled [`good first issue`](https://github.com/ambujbansal/echoes/labels/good%20first%20issue) or [`help wanted`](https://github.com/ambujbansal/echoes/labels/help%20wanted).
- Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

- Code and tooling: [MIT](LICENSE)
- Original narrative content, city packs, design docs, and art: [CC BY 4.0](LICENSE-CONTENT)
- Third-party attributions: [ATTRIBUTION.md](ATTRIBUTION.md)
- Remixing or publishing a city pack? See the [custom pack & remix FAQ](CONTRIBUTING.md#can-i-remix-or-publish-my-own-city-pack).

By opening a pull request you agree your contribution is licensed under this same split (see [CONTRIBUTING.md](CONTRIBUTING.md#licensing-of-contributions)).
