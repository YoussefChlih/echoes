# Unity Client (Planned)

This folder is the placeholder for the Unity 2022 LTS + AR Foundation mobile client (iOS/Android).

**Status:** planned — no Unity project has been created yet.

## Planned layout

```text
game/
  Assets/
    App/          # bootstrap, scene flow, DI/service locator
    Core/         # save, clock/scheduler, events, analytics adapters
    Content/      # schemas, loaders, manifests, validators
    Narrative/    # echo runtime, tone, endings, flags
    MapGPS/       # location provider, proximity rules, route/district logic
    AR/           # AR Foundation overlay, anchor alignment, non-AR fallback
    Archive/      # timeline, tokens, deduction minigame
    UI/           # phone-fiction screens
    Tests/
      EditMode/
      PlayMode/
  Packages/
  ProjectSettings/
```

## Getting started (when Unity is available)

1. Install Unity Hub + Unity 2022 LTS with Android Build Support.
2. Create/open the Unity project in this folder.
3. Port the deterministic rules from `src/echoes_core/` into C# assemblies under `Assets/`.
4. Implement the UI from `docs/wireframes/`.

iOS builds require macOS + Xcode (or a Mac CI runner). See `docs/Echoes_Agile_Implementation_Plan.md` for the full plan.
