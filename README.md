# Echoes of Yesterday

A location-based narrative mystery game concept/prototype for iOS and Android: you inherit an old phone that receives 1998 messages tied to real places in your city. Walk to locations, unlock memory reveals, and shape one of multiple endings through your responses.

> Status: **Local planning + initial code scaffold**. This repo is prepared to be pushed to GitHub later.

## Repo contents

- `docs/` — design/GDD/brief PDFs, agile implementation plan, wireframes.
- `game/` — Unity-oriented project structure placeholder (to be initialized with Unity 2022 LTS).
- `content/` — content schemas and pilot city content pack.
- `tools/` — content validation and local dev tooling.
- `backend/` — optional backend placeholder (Firebase/Cloud Functions), no secrets.

## Design direction

- **Core loop:** Receive echo -> Locate -> Unlock -> Respond.
- **Pacing:** One echo/day, 3–20 min sessions, save after every step.
- **Unlock paths:** GPS visit (< 40m) gives full memory + token; deduction gives standard memory, no token.
- **Tone:** Comfort / Confront / Silence affects narration/flags/endings (not hard plot branching).
- **Target scope:** 60 echoes, 5 endings, AR reveal with mandatory non-AR fallback.
- **Open/free plan:** Intended to be fully free and open-source on GitHub; remove IAP/paywall in public build.

See: [`docs/Echoes_Agile_Implementation_Plan.md`](docs/Echoes_Agile_Implementation_Plan.md).

## Initial wireframes

![Wireframe overview](docs/wireframes/00_overview.png)

## Local development (current scaffold)

This machine currently does not have Unity/.NET SDK installed in PATH, so the repo includes a **Python reference domain implementation** for the core game logic. It is testable locally and can be ported into Unity C#.

### Requirements
- Python 3.10+ (3.14 available on this machine)
- Git

### Run tests

```powershell
cd C:\Users\Bansals\Downloads\echoes
py -m pytest -q
```

### Validate pilot content

```powershell
py tools/validate_content.py content/city-packs/pilot-city
```

### Run a simple CLI demo

```powershell
py -m echoes_cli.demo
```

### Run interactive CLI (saves to `.local/save.json`)

```powershell
$env:PYTHONPATH='src'
py -m echoes_cli.app list
py -m echoes_cli.app visit echo_001
py -m echoes_cli.app respond echo_001 comfort
```

### Run local web prototype

```powershell
$env:PYTHONPATH='src'
py -m echoes_cli.server --port 8765
```

Then open `http://127.0.0.1:8765`. The prototype uses the pilot content pack, supports visit/deduction unlocks, response choices, and local save persistence.

## Planned Unity setup (when Unity installed)

1. Install Unity Hub + Unity 2022 LTS + Android Build Support.
2. Create/open Unity project in `game/`.
3. Port domain logic from `src/echoes_core/` into `game/Assets/` C# assemblies.
4. Implement UI screens based on `docs/wireframes/`.
5. Add device GPS/AR adapters and Android/iOS builds.

## Open source / GitHub plan

Before pushing publicly:
- Confirm split licensing (code MIT, original content CC BY 4.0, third-party attributions).
- Ensure no secrets, keystores, or proprietary assets are committed.
- Add CI, issue templates, CODE_OF_CONDUCT, CONTRIBUTING, SECURITY.
- Decide distribution: GitHub Releases/itch.io first.

## License

- Code: [MIT](LICENSE)
- Original content: see [LICENSE-CONTENT](LICENSE-CONTENT)
- Third-party: see [ATTRIBUTION.md](ATTRIBUTION.md)
