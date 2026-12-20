# Changelog

All notable changes to this project will be documented in this file.

## [v0.1.0] - 2026-12-20

**Playable Pilot Slice**

First public prototype release: a playable local slice of *Echoes of Yesterday*.

### Added

- 5-echo pilot content pack with real-world locations and three-tone response choices (`comfort`, `confront`, `silence`).
- Visit unlock (GPS-radius rule in core logic; simulated in the prototype) and deduction unlock (standard memory, no token).
- Tone history and ending tendency evaluation (reconciliation / exposure / preservation and mixed variants).
- One-echo-per-day scheduler with optional memory-flood support.
- Versioned local JSON save with atomic writes.
- Interactive CLI (`play.py`): list, open, visit, deduction, respond, reset.
- Local browser prototype (`serve.py`) with inbox, unlock actions, responses, and save/reset.
- Content validation tool and pytest suite (13 tests).
- GitHub Actions CI for tests and content validation.
- Project docs: GDD, project brief, agile implementation plan, wireframes, and a 1280x640 social preview.

[Unreleased]: https://github.com/ambujbansal/echoes/compare/v0.1.0...HEAD
[v0.1.0]: https://github.com/ambujbansal/echoes/releases/tag/v0.1.0
