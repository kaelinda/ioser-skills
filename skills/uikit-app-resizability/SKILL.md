---
name: uikit-app-resizability
description: >-
  Audit or migrate Swift and Objective-C UIKit apps for changing window sizes,
  split-screen multitasking, and scene-based lifecycle. Use for legacy screen
  globals, orientation or device-based layout, stale safe-area or trait values,
  and foundational iPhone Duo readiness. Classify candidates before editing,
  preserve valid non-layout uses, and report build and runtime evidence separately.
---

# UIKit App Resizability

Make decisions from the current view's available space and environment. Complete
both the initial layout and its response to later changes. Use this skill for the
foundation; use `uikit-iphone-duo` separately for verified Duo-specific APIs.
This folder is independently usable and does not require that other skill.

## Set the scope and mode

- **Audit:** inspect and report. Do not modify application source, project settings,
  deployment targets, or dependency versions. An explicitly requested report file
  is permitted; the bundled scanner only writes when given `--output`.
- **Migrate:** when the user authorizes fixes, apply the smallest complete changes
  in the named scope. Preserve unrelated behavior, guards, availability checks,
  formatting, and public contracts. Do not seek confirmation again for already
  authorized routine work.
- Resolve unclear product behavior or a public contract before changing it. Record
  an unresolved candidate as `blocked` with the missing decision; do not invent a
  fallback, force a diff, or scatter TODO comments to simulate completion.
- For a named file, inspect that file and required local context. Record project
  configuration as out of scope instead of searching unrelated projects.

If the installed Xcode supports it, first consider Apple's current skill via
`xcrun agent skills export`. Check the command's help and output before choosing
an export destination. Export is an optional installation action, not a required
step in a read-only audit. It does not validate the application.

## Read only the needed task

| Candidate or goal | Task reference |
| --- | --- |
| Screen bounds, scale, global window lookup, cached geometry | [Screen and environment](references/screen.md) |
| Portrait/landscape used to choose layout | [Orientation](references/orientation.md) |
| AppDelegate-only UI ownership or missing scene routing | [Scene lifecycle](references/scene-lifecycle.md) |
| Fixed offsets, asymmetric insets, keyboard avoidance | [Safe area](references/safe-area.md) |
| Phone/pad checks used to infer available space | [Interface idiom](references/idiom.md) |

For a whole-app migration, consider all five tasks. For a narrow request, run only
the relevant tasks. Read [reference.md](reference.md) for versions and sources,
[original examples](references/examples.md) for classification cases, and the
[audit report template](assets/audit-report-template.md) when reporting results.

## 1. Record project prerequisites

Identify the target, scheme, configuration, SDK, deployment target, languages,
and whether the project uses UIKit, SwiftUI, or both. Resolve settings for each
affected target/configuration; never conclude from one plist or one `.xcconfig`.

When Xcode is available, use the selected project's `xcodebuild
-showBuildSettings` output and the resulting built `Info.plist`, if one exists.
Account for generated plist values, target overrides, conditional settings,
inheritance, and command-line overrides. Record unavailable evidence explicitly.
Do not describe raw file scanning as effective-setting resolution.

Check launch-screen configuration, supported orientations, scene configuration,
and the **values**, not merely the presence, of `UIRequiresFullScreen` and
`UIRequiresFullScreenIgnoredStartingWithVersion`. Keep these checks read-only
until the migration scope includes configuration changes. A false full-screen
value is not an opt-out; an unresolved expression is unknown.

With an iOS 27-or-later SDK, a true `UIRequiresFullScreen` can select discrete
resizing on iOS/iPadOS 27; it does not guarantee a fixed scene size. The ignored-
starting-with key controls when that compatibility behavior stops applying.
Follow the precise conditions in [TN3192](https://developer.apple.com/documentation/technotes/tn3192-migrating-your-app-from-the-deprecated-uirequiresfullscreen-key).
Do not remove either key or change its threshold just to silence a finding.

Scene lifecycle adoption and support for multiple simultaneous scenes are separate
decisions. Inspect lifecycle wiring even when the application remains single-window.

## 2. Inventory candidates

Use the bundled [Python 3 standard-library scanner](scripts/audit.py), substituting the actual skill
directory and project/file path:

```bash
python3 "<skill>/scripts/audit.py" "<project-or-file>"
python3 "<skill>/scripts/audit.py" "<project-or-file>" --format json --output "<report.json>" --exclude "Vendor/**"
```

Choose a new `.md`, `.markdown`, or `.json` output path: existing files are never
overwritten. Exit status 0 means the recorded scan scope was read successfully;
status 2 means an invalid input, incomplete scan, or output error. Candidate count
does not control the exit status.

The scanner is a text-based **candidate finder**, not a Swift/Objective-C parser,
an automatic fixer, or a compatibility test. It cannot resolve macros, inheritance,
active build conditions, effective build settings, or semantic intent. Inspect its
`inventory.skipped` entries and exclusions. A successful scan means the scan ran;
zero findings does not prove adaptation is complete.

## 3. Classify every candidate

Read surrounding declarations, callers, view ownership, and lifecycle timing.
Ask what value the consumer needs: container geometry, rendering scale, scene
orientation, platform capability, or process-level state. Use existing local
context before adding a parameter. Never infer class inheritance from a filename.

Keep the detector's `needs-review` status as provenance. Record a separate review
status for every finding: `needs-review`, `fix-recommended`, `changed`, `retained`, or `blocked`.
Attach semantic evidence and a reason. A valid retained use is a completed review,
not an excuse to edit unrelated code. Track files that need manual inspection even
when the text scanner did not match them.

In audit mode, mark a confirmed issue `fix-recommended` and describe the proposed
change. Reserve `changed` for an actual source change and `needs-review` for a
candidate whose semantic review is still outstanding.

## 4. Apply a complete migration

- Use view bounds for that view's layout and its traits for its environment.
  Use the attached scene's screen only when actual display information is needed.
- When a value is stored in a property, constraint, layer, or rendered image,
  provide a verified path to refresh it. Initial assignment alone is insufficient.
- Select trait registration or supported automatic tracking according to the
  deployed OS. Preserve a working older-system path; runtime availability does
  not make a missing SDK symbol compile.
- Allow necessary dependent edits: registration, helpers, callers, and lifecycle
  wiring. Keep them tied to the same requirement; avoid unrelated cleanup.
- Preserve control flow unless changing that condition is the actual migration.
  Reuse existing update helpers and avoid duplicate observers or registration.

## 5. Validate and report

Review the diff and resolve every inventory item. Report static scan, semantic
review, build, and runtime validation separately with commands and evidence.
Use `pass`, `fail`, or `not-run` for checks; give a reason for every `not-run`.
Never infer a successful build or runtime result from inspection or screenshots.

Where available, build the affected configurations and exercise narrow/wide
resizing, repeated transitions, rotation, asymmetric safe areas, keyboard changes,
and the oldest supported OS. Check that selection, navigation, text entry, scroll
position, and focus survive resizing. Test independent scenes only when that
capability is enabled. Do not claim manual checks ran when no simulator or device
was available.

## Provenance

The task decomposition and audit discipline were informed by funsiyuan's
[App Resizability archive](https://github.com/funsiyuan/iPhone-Duo-Skill-apple-app-resizability/tree/088c4b5f9e5bc30c33e368eb181655e34b90e9f3).
That snapshot has no independent license grant. This skill's wording, examples,
and tooling are original; technical recommendations are grounded in the Apple
sources listed in [reference.md](reference.md). No upstream skill files are bundled.
