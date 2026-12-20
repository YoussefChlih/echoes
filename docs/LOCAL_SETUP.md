# Local Setup

## Current local scaffold

Because Unity/.NET SDK were not available in PATH on this machine, the repo includes a Python reference core for the deterministic gameplay domain. This lets us test the game logic now and port to Unity C# later.

## Prerequisites

- Python 3.10+
- Git

## Install dev dependency

```powershell
cd C:\Users\Bansals\Downloads\echoes
py -m pip install --user -r requirements-dev.txt
```

## Run tests

```powershell
$env:PYTHONPATH='src'
py -m pytest -q
```

## Validate content

```powershell
py tools/validate_content.py content/city-packs/pilot-city
```

## Run CLI demo

```powershell
$env:PYTHONPATH='src'
py -m echoes_cli.demo
```

## Run interactive CLI

```powershell
$env:PYTHONPATH='src'
py -m echoes_cli.app list
py -m echoes_cli.app visit echo_001
py -m echoes_cli.app respond echo_001 comfort
```

## Run local web prototype

```powershell
$env:PYTHONPATH='src'
py -m echoes_cli.server --port 8765
```

Open `http://127.0.0.1:8765` to test the pilot echo flow in a browser.

## Next (Unity)

1. Install Unity Hub + Unity 2022 LTS + Android Build Support.
2. Create Unity project in `game/`.
3. Port `src/echoes_core` logic to C# domain assemblies.
4. Build UI from `docs/wireframes/`.
5. Add Android GPS/AR adapters; use Mac CI for iOS builds.
