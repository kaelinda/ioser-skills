# iPhone Duo Pre-Release Acceptance Matrix

Goal: verify that a user can start a task on the outer display, continue across full unfold, half-fold, rotation, and multitasking, and return without losing state or losing access to critical controls. Keep the app's existing Minimum Deployment Target unless a separate product requirement changes it.

## 1. Build & Environment Baseline

Build with an Xcode release that includes the iOS 27.1 SDK or later, and install the Simulator runtimes you intend to test. Do not guess simulator names, UDIDs, schemes, or `simctl` fold commands:

```bash
xcodebuild -version
xcodebuild -showsdks
xcodebuild -list -workspace YourApp.xcworkspace
xcrun simctl list devices available
xcodebuild -workspace YourApp.xcworkspace -scheme YourScheme \
  -destination 'platform=iOS Simulator,id=YOUR_SIM_UDID' \
  -resultBundlePath './Duo-Result.xcresult' test
```

Replace placeholders with your workspace (or `-project`) and scheme, and use a fresh `.xcresult` path per run. `xcodebuild test` runs only the project's existing tests; it does not automatically exercise folding poses. Exercise fold, unfold, and posture transitions in **Xcode -> Device Hub -> iPhone Duo Simulator** and record the exact pose and orientation. Without macOS/Xcode toolchain execution, mark build/simulator/device checks as `not-run`—never substitute static scan results.

## 2. Core Acceptance Matrix (D01–D10)

Start with a real entry point covering list, detail, text entry, and save, then add high-risk feature journeys. For every row executed, record device/OS, build SDK, commit, starting state, actual outcome, and screenshot or `.xcresult` artifact.

| ID | Trigger & Steps | Required Observation | Primary Method |
| --- | --- | --- | --- |
| D01 | Cold-launch on outer display -> navigate to deep detail -> enter unsaved text -> unfold fully -> fold closed | Same record, draft text, and navigation stack remain intact; no duplicate submission or reload overwriting the draft | Device Hub; physical device for critical input |
| D02 | Scroll to mid-list/detail and select an item -> unfold -> fold closed | Selection stays intact; scroll anchor stays on the same semantic item or nearest sensible position (exact pixel offset not required) | Device Hub + UI assertions |
| D03 | Inner display flat -> half-folded book posture -> half-folded tabletop posture | Action buttons, interactive cards, and readable text do not straddle an active fold; both sides remain operable; flat pose does not force a blank fold gap | Device Hub screenshots per posture |
| D04 | Change posture while a sheet, popover, or menu is presented; then dismiss and navigate back | No unreachable actions, detached popover anchors, or broken back navigation; recoverable path after dismissal | Device Hub |
| D05 | Trigger navigation, toolbar, tab bar, and edge actions on both outer and inner displays | System bar items remain tappable when bars move to a vertical edge; custom bars do not collide with status bar, camera cutout, or system regions | Device Hub + physical device |
| D06 | Supported rotations, inner-display Split View (left and right), and extreme narrow/short windows (Resizable Simulator or iPhone Mirroring if supported) | Layout does not assume landscape is wide or regular equals iPad; core actions remain reachable under tight compression | Device Hub, physical device, Mirroring |
| D07 | Largest Accessibility Dynamic Type, VoiceOver, RTL/long strings, Dark Mode; open keyboard and change posture | Labels remain legible/accessible; reading order and focus recover; submit button stays reachable; no double-counted safe-area insets | Physical device preferred |
| D08 | Minimum supported iOS runtime and standard iPhone/iPad (within supported targets) | No unguarded iOS 27.1 symbol calls; existing navigation and layout fallbacks have no regression | Matching Simulator / device |
| D09 | Media / canvas / map (if applicable): play, drag, or edit -> repeatedly fold, unfold, and half-fold | Playback position, object focus, and undo history stay continuous; no accidental cropping or mis-taps; confirm camera/audio/frame pacing on hardware | Simulator functional pass + physical device |
| D10 | Multi-window apps only: open second scene on inner display -> fold to outer display -> close/cancel second window | New-window entry degrades gracefully where unavailable, errors are handled, and per-scene UI state stays isolated | Device Hub + physical device |

## 3. Release Gates & Testing Layers

- **Release blockers:** crash, lost draft, wrong selected item, duplicate network write, unreachable button or back navigation, or core controls occluded by system cutouts or active folds.
- **Track separately:** minor animation, spacing, or scroll-anchor regressions where the task still succeeds. Never report `not-run` as `pass`.
- **Unit tests:** cover pure layout logic—breakpoint stability (no oscillation), empty/out-of-bounds/horizontal/vertical reserved regions, narrow-side fallback keeping primary actions reachable, and RTL coordinate behavior.
- **Performance:** compare before/after on physical hardware with Instruments under identical inputs and build configuration; do not treat Simulator frame drops as hardware metrics.

## 4. Reusable Verification Record Template

```text
Screen / User Journey:
Commit / Build / Linked SDK / Minimum Deployment Target:
Device & Runtime (Device Hub / Physical Hardware / Standard iPhone):
Starting State -> Posture Transition -> Expected -> Actual:
Critical Controls, Route, and Draft Continuity:
Evidence Links (xcresult / screenshots / logs):
Untested Environments, Risks, and Fallback:
```

## Official References

- [Xcode Device Hub](https://developer.apple.com/documentation/xcode/interacting-with-your-app-in-device-hub)
- [Apple: Prepare your app for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/)
- [Xcode 27.1 Release Notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_1-release-notes)
