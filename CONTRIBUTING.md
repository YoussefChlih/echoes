# Contributing

Thanks for your interest in Echoes of Yesterday.

## Current status

The project has a playable local prototype (Python CLI + browser) with tested, content-driven core rules. The mobile client will be built in Unity (C#); the Python core is the reference implementation.

## Development setup

> **Windows:** use `py` as shown. **macOS / Linux:** use `python3` instead of `py`.

```powershell
git clone https://github.com/ambujbansal/echoes.git
cd echoes
py -m pytest -q
py tools/validate_content.py content/city-packs/pilot-city
```

## Guidelines

- Keep core gameplay logic deterministic and testable.
- Add/update tests for domain rules (scheduler, tone, endings, unlocks, save migrations).
- Validate content changes with `tools/validate_content.py`.
- Do not commit secrets, signing keys, or proprietary assets.
- For UI changes, include screenshots/wireframe updates.

## Pull requests

- Create a focused branch (`feat/...`, `fix/...`, `content/...`, `docs/...`).
- Include acceptance criteria and test evidence.
- Keep PRs small and reviewable.
