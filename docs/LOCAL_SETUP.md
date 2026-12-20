# Local Setup

## Current local scaffold

The current reference prototype is Python, so you can test the deterministic gameplay rules now and port them to Unity C# later. Unity/.NET SDK is only needed for the planned mobile client.

## Prerequisites

- Python 3.10+
- Git

## Install dev dependencies

Clone the repo and move into it first:

```text
git clone https://github.com/ambujbansal/echoes.git
cd echoes
py -m pip install -r requirements-dev.txt
```

## Run tests and content validation

```text
py -m pytest -q
py tools/validate_content.py content/city-packs/pilot-city
py tools/sync_status.py --check
```

## Run the CLI

```text
py play.py list
py play.py open echo_001
py play.py visit echo_001
py play.py respond echo_001 comfort
```

`play.py` adds `src/` to the Python path for you. On macOS/Linux use `python3` instead of `py`.

## Optional: install console commands

```text
py -m pip install -e .
echoes list
echoes-serve --port 8765
```

## Run local web prototype

```text
py serve.py --port 8765
```

Open `http://127.0.0.1:8765` to test the pilot echo flow in a browser. Use the **Map** tab to request browser geolocation, compare your distance with each echo's 40 m radius, and unlock with GPS or the demo-visit fallback.

## Run without launchers (module form)

```text
$env:PYTHONPATH='src'   # PowerShell; use `set PYTHONPATH=src` in cmd.exe
py -m echoes_cli.app list
py -m echoes_cli.demo
py -m echoes_cli.server --port 8765
```

## Next (Unity)

1. Install Unity Hub + Unity 2022 LTS + Android Build Support.
2. Create the Unity project in `game/`.
3. Port `src/echoes_core` logic to C# domain assemblies.
4. Build UI from `docs/wireframes/`.
5. Add Android GPS/AR adapters; use Mac CI for iOS builds.
