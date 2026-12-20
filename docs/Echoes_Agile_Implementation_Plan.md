# Echoes of Yesterday — Agile Implementation Plan

**Document type:** Design, development, testing, and progress plan  
**Date:** 2026-11-29  
**Workspace:** `C:\Users\Bansals\Downloads\echoes`  
**Source documents:**
- `echoes_project_brief.pdf` — High-Level Project Goal, Outline & Feasibility Analysis (November 2026)
- `echoes_game_design_document.pdf` — Game Design Document v1.0 (November 2026)

---

## 1. Executive Summary

*Echoes of Yesterday* is a location-based narrative mystery game for iOS and Android. The player inherits a grandfather's old phone that receives messages dated 1998 from a woman named Mara. Messages are tied to real places in the player's city. Visiting a location unlocks an AR memory overlay; player responses shape one of five endings.

This plan translates the PDF design into an **agile, incremental delivery plan** with a **robust and scalable architecture**. The strategy is to ship working software early, validate with real users, and gate full production behind a playable vertical slice.

**Recommended immediate path:** build a 15-echo vertical slice first (G0/G1), validate on real devices and with closed beta testers, then commit to full 60-echo production.

---

## 2. Scope Baseline (From PDFs)

| Area | Target | Source |
|---|---|---|
| **Product** | Location-based narrative mystery for iOS and Android; player's city becomes the story level | Brief §1, GDD §1-2 |
| **Fantasy/premise** | Inherit Tomas's old phone; receive 1998 texts from Mara; reconstruct a trail that is more than love letters | GDD §3 |
| **Core loop** | Receive echo -> Locate -> Unlock -> Respond. One echo/day; 3–20 min/session; save after every step | GDD §4 |
| **Content scope** | 60 echoes, 5 districts/acts, 60 visit tokens, 5 endings | GDD §3, §5, §9 |
| **Unlock paths** | **Visit path:** GPS < 40m triggers AR overlay, full memory, collectible token, bonus epilogue lines. **Deduction path:** Archive cross-reference minigame, standard memory, no token | GDD §5.1 |
| **Tone system** | Comfort / confront / silence responses; choices do not branch plot, they bend narration, Act III scenes, and ending | GDD §3, §5.3 |
| **Endings** | Reconciliation, exposure, preservation, release, secret "last message" ending requiring all 60 echo tokens | GDD §3 |
| **AR reveal** | AR Foundation image-anchored overlays + gyro alignment; lightweight; non-AR fallback as full-screen illustration with parallax tilt | GDD §8 |
| **Monetization** | Free: echoes 1–15. $4.99 one-time: full 60-echo story + all endings. $2.99 DLC: new city chapter, community-voted. No ads, no consumables, no energy | GDD §10 |
| **Tech direction** | Unity 2022 LTS + AR Foundation; native GPS/LocationService; serverless backend (Cloud Functions + Firestore, ~$30–80/mo launch scale); watercolor art pipeline; 60 voice fragments; internal Unity city-authoring editor tool | GDD §11 |
| **Roadmap/budget** | Lean ~$53–78K solo+contractors; funded ~$170–235K. Break-even ~171K downloads at 8% conversion with one DLC city. Build 15-echo vertical slice first (~$15K / 4 months) | Brief §4-5, GDD §12 |
| **Key risks** | Discovery, geographic scalability, GPS drain/mid-range perf, scope creep, daily pacing vs binge players | Brief §3.3, GDD §13 |

### Current development machine readiness

| Item | Status | Implication |
|---|---|---|
| Windows 11 Home 64-bit, 16 GB RAM, Intel Iris Xe | Available | Suitable for Unity Editor development and light testing |
| Android Studio + Android SDK + adb + emulator | Available | Android build/test possible; emulator not reliable for real GPS/AR |
| Java 17 | Available | Supports Android toolchain |
| Unity Hub / Unity Editor | **Not installed** | Required before implementation starts |
| macOS / Xcode | **Not available on this machine** | iOS build, signing, simulator/device deployment require Mac or Mac CI |

---

## 3. Product Goals and Success Criteria

### 3.1 Product goals

1. **Deliver the core fantasy early**: player receives an echo, walks/locates it, unlocks a memory, and responds with emotional tone.
2. **Validate before scaling**: prove the 15-echo Act I experience before committing to 60 echoes.
3. **Build for scale**: architecture must support new cities, DLC packs, localization, and content patches without gameplay rewrites.
4. **Respect player constraints**: offline-capable local play, short sessions, battery-aware GPS, AR fallback, no exploitative monetization.

### 3.2 Success criteria by stage

| Stage | Success criteria |
|---|---|
| **Prototype (G0)** | Act I paper/Twine flow validated; 10 playtesters complete the loop on real locations |
| **Vertical slice (G1)** | 15 echoes playable end-to-end on Android; save/resume reliable; GPS unlock and AR/fallback work; closed beta (~50) feedback collected |
| **Production (G2)** | 60 echoes, 5 endings, deduction mode, Archive/tokens, IAP, backend sync; soft launch metrics instrumented |
| **Launch (G3)** | Store release; crash-free target met; purchase/restore stable; D1/D7/D30 retention and conversion tracked |

---

## 4. Robust and Scalable Target Design

### 4.1 Architecture principles

- **Content-driven, not code-driven**: Echoes, locations, districts, responses, endings, and AR assets are authored as data. Adding a city/chapter should be a content pack + validation, not a gameplay code rewrite.
- **Local-first, sync-optional**: Core gameplay works offline. Cloud handles entitlements, anonymous token sync, polls, and optional remote config.
- **Testable domain core**: Narrative, tone, scheduler, unlock, deduction, and ending logic are pure C# with no Unity engine dependencies. Unity adapters handle GPS, AR, UI, storage, and IAP.
- **Adapter boundaries**: External systems are accessed through interfaces so real implementations can be swapped for mocks, spoofers, or replay fixtures in tests.
- **Version everything**: Save schema, content schema, and content manifests carry versions; migrations and compatibility checks are mandatory.
- **Graceful degradation**: No GPS accuracy -> retry/manual refresh; no AR/camera -> parallax fallback; no network -> local play; no purchase service -> cached entitlement.
- **Observability by design**: Analytics, logs, and crash reporting are behind interfaces and do not become gameplay dependencies.

### 4.2 Layer/module design

```text
Presentation (Unity UI / Scenes)
  Inbox | Map | AR Reveal | Archive | Settings | Store | Debug Overlay

Application / Use Cases
  EchoSessionService      - receive/open/complete echo
  ProgressService         - save, resume, migration, state transitions
  UnlockService           - GPS visit or deduction unlock
  EntitlementService      - free 1-15, $4.99 unlock, DLC city
  SyncService             - optional backend sync, offline queue

Domain (Pure C#, unit-tested)
  EchoScheduler           - one-per-day, timezone/DST, memory flood rule
  ToneEvaluator           - comfort/confront/silence history
  EndingEvaluator         - 5 endings, secret ending requires 60 tokens
  DeductionRules          - fragment matching, standard memory unlock
  UnlockRules             - radius/accuracy/staleness checks
  ContentValidator        - schema, IDs, refs, assets, route sanity
  SaveMigration           - vN -> vN+1 migrations

Infrastructure (Adapters)
  IClock                  - SystemClock / DebugClock
  ILocationProvider       - UnityLocation / MockLocation / GPXReplay
  IARPresenter            - ARFoundationPresenter / ParallaxFallbackPresenter
  ISaveStore              - EncryptedLocalFileStore / InMemoryStore
  IContentRepository      - AddressablesPackRepository / LocalDevRepository
  IIapService             - UnityIAP / MockIAP
  IBackendClient          - FirebaseClient / NoopOfflineClient
  IAnalytics              - Analytics SDK / DebugAnalytics

Content Pipeline
  Authoring tool -> Validation -> Pack build -> Manifest -> Runtime load
```

### 4.3 Proposed repository/project structure

```text
echoes/
  docs/
    Echoes_Agile_Implementation_Plan.md
    echoes_project_brief.pdf
    echoes_game_design_document.pdf
  game/                          # Unity project (created in S0)
    Assets/
      App/                       # bootstrap, scene flow, DI/service locator
      Core/                      # save, clock/scheduler, events, logging, analytics
      Content/                   # schemas, loaders, manifests, validators
      Narrative/                 # echo runtime, tone, endings, flags
      MapGPS/                    # location provider, proximity, route/district logic
      AR/                        # AR Foundation overlay, anchor alignment, fallback
      Archive/                   # timeline, tokens, deduction minigame
      UI/                        # phone-fiction screens and view models/presenters
      Monetization/              # IAP, entitlements, restore, store gates
      EditorTools/               # city authoring, pin drop, QA report, validators
      Tests/
        EditMode/                # pure domain and content validation tests
        PlayMode/                # scene/integration tests
    Packages/
    ProjectSettings/
  backend/                       # optional Firebase/Cloud Functions (S5+)
    functions/
    firestore/
  tools/                         # content export/validation scripts if needed
```

> Note: The Unity project should be created in a subfolder (e.g., `game/`) to keep PDFs/docs clean at workspace root.

### 4.4 Core data contracts (initial)

| Entity | Key fields | Design notes |
|---|---|---|
| **CityPack** | `cityId`, `version`, `name`, `districts[]`, `locations[]`, `echoes[]`, `assetManifest`, `minAppVersion` | Unit of deployment/scaling. Pilot city now; DLC city later. Loaded by manifest. |
| **Echo** | `id`, `cityId`, `act`, `district`, `dayIndex`, `locationId`, `previewText`, `fullMemory`, `standardMemory`, `arAssetId`, `fallbackAssetId`, `fragments[]`, `choices[3]`, `tokenId` | Choices include `tone`, `text`, and `flags/effects`; no hardcoded plot branching. |
| **Choice** | `id`, `tone` (`comfort|confront|silence`), `text`, `flags[]`, `narrationTags[]` | Used by tone/ending evaluator and Act III scene gating. |
| **Location** | `id`, `cityId`, `lat`, `lng`, `radiusM` (default 40), `district`, `anchorType`, `anchorAssetId`, `fallbackAssetId` | Validate coordinates, duplicate proximity, and walkability metadata. |
| **PlayerSave** | `saveVersion`, `playerIdLocal`, `cityId`, `currentEchoId`, `completedEchoes[]`, `unlockedEchoes[]`, `toneHistory[]`, `tokens[]`, `flags{}`, `scheduleState`, `entitlements`, `settings`, `lastSavedAt` | Atomic write after every step. Migrated on load. |
| **ScheduleState** | `nextEchoAvailableAt`, `lastEchoCompletedAt`, `timezone`, `memoryFloodUnlocked`, `debugOverrides` | Handles one-per-day pacing and post-Act III binge mode. |
| **Entitlements** | `fullGameUnlocked`, `ownedCityPacks[]`, `purchaseReceipts/cache`, `restoreState` | Cached locally; verified/refreshed when online. |
| **EndingRule** | `id`, `priority`, `requiredFlags[]`, `toneProfile`, `requiresAllTokens`, `endingAssetId` | Data-driven deterministic evaluator; test fixtures per ending. |
| **AnonymousTokenDrop** | `dropId`, `locationId`, `payloadType`, `payloadRef`, `createdAt`, `moderationState` | No usernames/chat. Opt-in only. Constrained payload and report/remove path. |

### 4.5 Key design decisions

| Decision | Recommendation | Rationale |
|---|---|---|
| **Engine** | Unity 2022 LTS + AR Foundation | Matches GDD; cross-platform iOS/Android; AR fallback manageable |
| **Domain logic** | Pure C# services, engine-agnostic | Fast unit tests, low coupling, easier refactor |
| **Content format** | ScriptableObjects/JSON during dev; validated pack manifest for runtime | Good editor workflow + scalable content delivery |
| **Save model** | Local atomic save, versioned, migration chain | Prevents progress loss; supports updates |
| **Daily pacing authority** | Local clock authoritative for UX; backend validates entitlements/sync only | Keeps offline play reliable; avoids brittle network dependency |
| **AR scope** | Image-anchored/gyro overlay only; mandatory parallax fallback | Controls scope; supports mid-range devices |
| **Backend** | Firebase/Cloud Functions + Firestore (S5+) | Matches GDD; sufficient for entitlements, sync, polls |
| **iOS delivery** | Abstract platform services now; build via Mac CI/TestFlight later | Windows machine cannot produce iOS builds natively |

---

## 5. Agile Delivery Plan

### 5.1 Delivery model

- **Cadence:** 2-week sprints (S0 may be 1 week for setup/walking skeleton).
- **Demo rule:** Every sprint ends with a working build/artifact, test summary, and known risks.
- **Gate rule:** Do not advance past a gate with unresolved P0/P1 defects in core loop, save, unlock, or purchase restore.
- **Parallel tracks:** Narrative/content and art/audio run alongside engineering after S0; QA/automation runs from S1 onward.

### 5.2 Increment roadmap

| Increment | Duration | Goal | Working/testable build | Key backlog items | Exit criteria |
|---|---:|---|---|---|---|
| **S0 - Walking skeleton** | 1 week | Establish robust foundation | Editor app boots, loads 1 sample echo from content, saves/restores state | Install Unity 2022 LTS; create project/repo structure; CI build; assembly definitions; content schema; local save + migration v1; debug console/logging | CI builds Editor/Android; sample echo round-trips through save/load; project runs on Windows |
| **S1 - Narrative playable** | 2 weeks | First real user test | Playable 5-echo narrative prototype: inbox, reader, 3 responses, tone log, resumable sessions | Phone UI shell; narrative runtime; choice/tone capture; content validator; mock clock; EditMode tests | 5-echo playthrough completable in Editor/Windows; save after every step verified; tone history recorded |
| **S2 - Map + GPS unlock** | 2 weeks | Real-world loop on device | Android build with map, pins, player dot, 40m proximity unlock, debug location spoof | `ILocationProvider`; permission flow; proximity rules; accuracy/staleness checks; battery-saver polling; GPX/mock replay; device logging | On Android device/mock route, echo unlocks at target radius; denied permissions handled; battery settings available |
| **S3 - Memory reveal + Archive** | 2 weeks | Core emotional payoff | Visit unlock shows AR memory or parallax fallback; token granted; Archive timeline visible | AR Foundation overlay; fallback presenter; token model; Archive UI; asset loading; performance baseline | Same echo playable in AR and fallback; token persists across restart; fallback works on non-AR/denied camera |
| **S4 - Vertical slice / Beta gate (G1)** | 2 weeks | Validate Act I with real users | Full 15-echo pilot, deduction path, one-per-day scheduler, settings, beta build | Deduction minigame; scheduler/DST rules; 15-echo content pack; content QA tool; closed beta instrumentation | 15-echo slice playable end-to-end; Android beta deployable; ~50 tester feedback plan ready; P0/P1 core defects triaged |
| **S5 - Backend + monetization** | 2 weeks | Launch-ready systems | Purchase gate at echo 15, restore purchases, entitlement cache, anonymous token sync, vote endpoint stub | Unity IAP; entitlement service; Firebase/Functions; anonymous device identity; remote config/feature flags; offline queue | Free 1–15 + $4.99 unlock works in sandbox; restore purchase verified; offline play unaffected by backend outages |
| **S6 - Full content + endings** | 3 weeks | Content complete | 60 echoes, 5 districts, tone-driven Act III flags, 5 endings, audio/art integration | Ending evaluator; content batch import/validation; audio hooks; localization string table; memory flood unlock rule; secret ending rule | All 5 endings reachable by deterministic test profiles; secret ending requires all 60 tokens; content validation passes |
| **S7 - Hardening + release (G3)** | 2 weeks | Release candidate | RC build with analytics, crash reporting, perf/battery tuning, store compliance | Device matrix; GPS/battery profiling; privacy/camera/location compliance; DLC city-pack loader; patch pipeline; store submission checklist | Crash-free target met; IAP/store checks pass; Android RC signed; iOS build queued on Mac CI/TestFlight |

### 5.3 Sprint backlog template (per story)

Each backlog item should include:

- **Story ID / title**
- **User value** — what player/dev/content author gets
- **Acceptance criteria** — observable behavior
- **Dependencies** — content, SDK, design, backend
- **Test notes** — unit/integration/device checks
- **Estimate** — story points or ideal days
- **DoD checklist** — code, tests, docs, telemetry, demo

### 5.4 Parallel tracks

| Track | Runs alongside | Output | Owner role |
|---|---|---|---|
| **Narrative/content** | S1–S6 | Story bible, echo scripts, district route QA, tone/ending coverage matrix | Writer/narrative designer |
| **Art/audio** | S2–S6 | Watercolor UI/assets, AR overlays, parallax fallbacks, VO/music, ambient soundscapes | Artist/audio/contractors |
| **QA/automation** | S1–S7 | Unit/playmode tests, device checklist, beta feedback triage, regression suite | Dev/QA |
| **Release/ops** | S5–S7 | Store listings, privacy policy, support flow, crash/analytics dashboards, CI/CD | Producer/dev/ops |

---

## 6. Detailed Testing and Quality Strategy

### 6.1 Test pyramid

| Layer | What to test | Method/tools | Cadence | Owner |
|---|---|---|---|---|
| **Unit (domain)** | Tone evaluator, ending rules, scheduler/DST, unlock rules, deduction rules, save migrations, content validators | Pure C# NUnit/EditMode tests; deterministic fixtures; CI | Every PR | Engineering |
| **Content validation** | Missing IDs/assets, invalid coordinates/radius, broken choice refs, unreachable echoes, ending coverage, token count = 60, district/act consistency | Unity editor validator + CI command-line check | Every content change | Content + Engineering |
| **Integration/PlayMode** | Scene flow, save/resume after every step, entitlement gate, AR/fallback switch, content loading, UI state | Unity PlayMode tests + mock adapters | Every PR/nightly | Engineering |
| **Device/manual** | GPS accuracy/drift, permissions, battery drain, AR tracking, mid-range performance, background/resume, notifications | Android physical device matrix; GPX replay/spoof for repeatability; profiling | S2 onward, every sprint | QA/Engineering |
| **Beta/UAT** | Walkability, pacing, narrative clarity, emotional impact, monetization friction, accessibility | Closed beta (~50) at S4; telemetry + surveys + bug reports | S4, pre-release | Product/QA |
| **Release/compliance** | IAP sandbox/restore, privacy/location/camera disclosures, crash-free rate, store metadata, content rating | Store checklists, staged rollout, smoke tests | S5, S7 | Release/Engineering |

### 6.2 Minimum device/quality matrix

| Dimension | Minimum target | Notes |
|---|---|---|
| **Android** | Mid-range Android device with ARCore support + one non-AR/low-end fallback device | Real GPS/AR validation required |
| **iOS** | iPhone with ARKit support via Mac CI/TestFlight before G3 | Not runnable natively on current Windows machine |
| **Windows Editor** | Primary dev environment | Fast iteration, not a substitute for mobile GPS/AR |
| **Network** | Online, offline, intermittent | Offline play must remain functional |
| **Permissions** | Location granted/denied, camera granted/denied, background location as needed | Graceful fallback messaging |
| **Performance** | App launch, map load, AR reveal, save/write, battery impact | Profile on mid-range devices |

### 6.3 Quality gates

- **PR gate:** No merge with failing unit/content tests or lint/build errors.
- **Sprint gate:** No sprint accepted without a demoable build artifact.
- **Beta gate (S4):** No beta without save migration test, GPS unlock test, AR fallback test, and crash logging enabled.
- **Release gate (S7):** No release if save migration, GPS unlock, purchase restore, or privacy disclosures regress.

### 6.4 Definition of Done (DoD)

A feature/story is **Done** when:

- Acceptance criteria are met and demoed in a working build.
- Unit/integration tests are added or updated; CI is green.
- Content/schema changes are validated; save migration is included if needed.
- No open P0/P1 defect for the feature.
- Telemetry/error handling exists for key flows.
- Degraded mode behavior is handled where applicable (offline, fallback, denied permission).
- Documentation/notes are updated (schema, config, known limitations).

---

## 7. Progress Tracking and Metrics

### 7.1 Agile ceremonies and artifacts

| Ceremony/artifact | Frequency | Purpose |
|---|---|---|
| **Sprint planning** | Start of sprint | Commit sprint goal and selected backlog |
| **Daily check-in** | Daily | Surface blockers, keep WIP limited |
| **Sprint review/demo** | End of sprint | Demo working build on target device/emulator |
| **Retrospective** | End of sprint | Improve process, update risk register |
| **Backlog refinement** | Weekly | Split stories, clarify acceptance criteria, estimate |
| **Artifacts** | Continuous | Sprint board, burnup chart, defect trend, demo build/video, release notes |

### 7.2 Key metrics

| Stage | Metric | Why it matters |
|---|---|---|
| **Development** | CI pass rate, domain test coverage, content validation errors, crash rate per build | Engineering health and regression control |
| **Vertical slice** | Echo completion rate, GPS unlock success, AR fallback rate, session length, D1/D7 retention | Validates core loop and usability |
| **Monetization** | Echo 15 -> purchase conversion, restore success, refund rate | Validates paywall and store reliability |
| **Launch** | Downloads, premium conversion, crash-free sessions, D30 retention, DLC interest/votes | Commercial and live-ops health |

### 7.3 Risk register

| Risk | Impact | Likelihood | Mitigation | Owner | Trigger |
|---|---|---:|---|---|---|
| GPS/AR unreliable across devices | Core loop breaks | High | Mock/GPX tests, accuracy thresholds, manual refresh, mandatory non-AR fallback, early real-device matrix | Engineering | Unlock failure rate > target in beta |
| Scope creep (60 echoes + AR + backend) | Schedule/budget blowup | High | Fixed scope, S4 gate, content-driven pipeline, 15–20% contingency | Product/Eng | Sprint spillover repeats 2+ sprints |
| iOS unavailable on Windows | Late iOS defects | Medium | Platform abstraction, Android-first, Mac CI/TestFlight by S5, early iOS smoke checklist | Engineering | iOS build not available before S6 |
| Save/content migration bugs | Player progress loss | Medium | Versioned schemas, atomic saves, migration tests, backup, staged rollout | Engineering | Any save corruption in test/beta |
| Anonymous token abuse/privacy | Moderation/legal risk | Medium | No chat/usernames, constrained payload, opt-in, report/remove path, minimal PII, privacy review | Product/Backend | Abuse report or policy review flag |
| Discovery/retention weak | Commercial failure | High | S4 beta validation, instrument funnel/retention, strong Act I hook, publisher/Kickstarter slice | Product/Marketing | Low D1/D7 or poor beta feedback |

---

## 8. Release and Environment Plan

### 8.1 Environments

| Environment | Purpose | Notes |
|---|---|---|
| **Local dev (Windows)** | Implementation, Editor tests, Android builds | Current machine is suitable after Unity install |
| **Android device lab** | GPS/AR/battery/permission validation | Use at least one AR-capable and one fallback-focused device |
| **Firebase dev/staging** | Entitlements, sync, polls, remote config | Separate from production; use sandbox/test data |
| **Mac CI/TestFlight** | iOS builds and beta distribution | Required before G3; can be deferred until S5/S6 if Android-first |
| **Production** | Live release | Feature flags, staged rollout, monitoring |

### 8.2 Release checklist (high level)

- [ ] All S7 quality gates pass.
- [ ] Save migration tested from previous released version.
- [ ] IAP purchase/restore tested in sandbox and release config.
- [ ] Location/camera/privacy disclosures reviewed.
- [ ] Crash reporting and analytics dashboards live.
- [ ] Content packs validated and signed/versioned.
- [ ] Rollback/kill-switch plan documented.

---

## 9. Immediate Next Steps (Actionable)

1. **Install Unity Hub + Unity 2022 LTS + Android Build Support** on this Windows machine.
2. **Create `game/` Unity project** with assembly definitions, test folders, and CI build script.
3. **Define content schemas** for `CityPack`, `Echo`, `Location`, `Choice`, and `PlayerSave` (versioned).
4. **Implement S0 walking skeleton**: load one sample echo, render inbox, save/restore state.
5. **Prepare S1 narrative prototype**: 5 echoes, 3-choice tone capture, deterministic tests for tone logging.
6. **Set up device test plan**: identify Android test device(s) for GPS/AR; plan Mac CI for iOS by S5.

---

## 10. Assumptions and Open Decisions

| Item | Assumption / decision needed | Impact |
|---|---|---|
| Unity license/setup | Team can install/use Unity 2022 LTS | Blocks S0 |
| Pilot city | One real pilot city selected for Act I route authoring | Needed for GPS/route validation |
| Narrative source format | Twine/script spreadsheet/JSON to be chosen | Affects content pipeline |
| Backend scope in beta | Firebase may be stubbed/mocked until S5 | Keeps early velocity high |
| iOS build path | Mac CI/cloud Mac/TestFlight required | Needed before iOS release |
| Anonymous token payload | Text/drawing constraints and moderation policy need final decision | Privacy/moderation risk |

---

## Appendix A — Suggested Sprint 0 Task Breakdown

| Task | Output | Acceptance |
|---|---|---|
| Install Unity 2022 LTS + Android module | Dev environment ready | Unity Editor opens project; Android build target available |
| Create Unity project in `game/` | Base project structure | Project compiles in Editor |
| Add assembly definitions | `Core`, `Content`, `Narrative`, `UI`, `Tests` | Domain tests run without Unity scene dependencies |
| Define schema v1 | C# models + JSON/sample content | Sample echo validates |
| Implement local save store | Atomic save/load + migration stub | State persists across restart |
| Build debug inbox screen | Load/display sample echo | Echo visible and selectable |
| Add CI build | Build/test workflow | CI runs on PR/push |

## Appendix B — Mapping to PDF Deliverables

| PDF recommendation | Plan response |
|---|---|
| Build 15-echo vertical slice first | S0–S4 culminate in G1 vertical slice/beta gate |
| One echo/day, interruptible sessions | `EchoScheduler`, atomic save after every step, memory flood rule |
| GPS visit + deduction path | S2 GPS unlock, S4 deduction minigame, shared unlock rules |
| AR lightweight + fallback | S3 AR Foundation presenter + mandatory parallax fallback |
| $4.99 unlock at echo 15, no ads/consumables | S5 entitlement/IAP gate, no ad SDKs |
| Serverless backend for scheduling/sync/polls | S5 Firebase/Cloud Functions/Firestore, local-first behavior |
| City authoring tool | S4/S6 editor tools: pin drop, echo attach, route QA, content validation |
| Community-voted next city | S5 vote endpoint stub, S7+ live ops; CityPack architecture supports DLC |