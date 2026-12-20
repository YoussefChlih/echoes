# Contributing

Thanks for your interest in Echoes of Yesterday.

## Current status

The project is in local planning/scaffold stage. The initial reference core is in Python for quick local testing; gameplay will be ported to Unity (C#) for mobile builds.

## Development setup

```powershell
git clone <repo-url>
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
