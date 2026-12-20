# Local Setup

## Current local scaffold

Because Unity/.NET SDK were not available in PATH on this machine, the repo includes a Python reference core for the deterministic gameplay domain. This lets us test the game logic now and port to Unity C# later.

## Prerequisites

- Python 3.10+
- Git

## Install dev dependencies

```powershell
cd C:\Users\Bansals\Downloads\echoes
py -m pip install -r requirements-dev.txt
```

## Run tests and content validation

```powershell
py -m pytest -q
py tools/validate_content.py content/city-packs/pilot-city
```

## Run the CLI

```powershell
py play.py list
py play.py open echo_001
py play.py visit echo_001
py play.py respond echo_001 comfort
```

`play.py` adds `src/` to the Python path for you. On macOS/Linux use `python3` instead of `py`.

## Optional: install console commands

```powershell
py -m pip install -e .
echoes list
echoes-serve --port 8765
```

## Run local web prototype

```powershell
py serve.py --port 8765
```

Open `http://127.0.0.1:8765` to test the pilot echo flow in a browser.

## Run without launchers (module form)

```powershell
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
