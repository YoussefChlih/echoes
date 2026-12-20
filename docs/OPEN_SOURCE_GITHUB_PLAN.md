# Open Source + GitHub Plan (for later push)

## Target model

**Recommended:** Fully free and open-source. Remove IAP/paywall from the public build. No ads, no consumables, no energy. Optional donations via GitHub Sponsors/Ko-fi/itch.io.

## Licensing

- Code: MIT (`LICENSE`)
- Original content/assets: CC BY 4.0 (`LICENSE-CONTENT`) after rights confirmation
- Third-party: original licenses listed in `ATTRIBUTION.md`

## Before pushing to GitHub

- [ ] Confirm all assets/content are redistributable.
- [ ] Remove secrets, keystores, service accounts, personal data.
- [ ] Add GitHub Actions CI for tests + content validation.
- [ ] Add issue/PR templates and branch protection.
- [ ] Publish with clear README, roadmap, and contribution guide.
- [ ] Use GitHub Releases/itch.io for free builds; evaluate F-Droid only if dependency/licenses are fully compatible.

## Suggested public repo checklist

- Public repo with topics: `unity`, `game`, `android`, `ios`, `narrative-game`, `open-source-game`
- Enable Issues/Discussions/Projects
- Protect `main` (PR + CI required)
- Add labels: `good first issue`, `help wanted`, `content`, `android`, `ios`, `accessibility`
