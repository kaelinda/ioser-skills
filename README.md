# ioser-skills

<p align="center">
  <img src="assets/hero.webp" alt="ioser-skills — UIKit Agent Skills, Liquid Glass components, and adaptive dual-screen layout concepts" width="960">
</p>

<p align="center">
  <strong>iOS Agent Skills for Modern SDKs (UIKit &amp; SwiftUI)</strong><br>
  Reusable guidance for app migration, Liquid Glass interfaces, and adaptive iPhone Duo layouts.
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a><br>
  <a href="#skills">Skills</a> · <a href="#install">Install</a> · <a href="#skill-previews">Previews</a> · <a href="#demos">Demos</a> · <a href="CONTRIBUTING.md">Contributing</a>
</p>

Agent skills for UIKit on current iOS SDKs. Each skill has a `SKILL.md` and reference material in the [Agent Skills](https://agentskills.io) layout. Task guides, scripts, and report templates travel with the skill that uses them.

The Liquid Glass and Duo skills are the UIKit counterparts of `swiftui-liquid-glass` and `swiftui-iphone-duo` in [fwc-swiftui-skills](https://github.com/FloWritesCode/fwc-swiftui-skills). The resizability skill adds a workflow for existing apps. All three are original write-ups; community influences and official technical sources are recorded in [ATTRIBUTION.md](ATTRIBUTION.md).

## Skills

| Skill | Use when |
| --- | --- |
| [uikit-app-resizability](skills/uikit-app-resizability/) | Audit or migrate an existing UIKit app: screen assumptions, orientation, idiom, safe areas, scene lifecycle, and evidence-based verification; Swift and Objective-C |
| [uikit-liquid-glass](skills/uikit-liquid-glass/) | Liquid Glass on iOS 26+: `UIGlassEffect`, glass button configurations, bars, scroll-edge effects, accessibility fallbacks |
| [uikit-iphone-duo](skills/uikit-iphone-duo/) | Foldable iPhone UIKit layout on the iOS 27.1 SDK: size class, scene geometry, reserved regions, arrangements, vertical bars, `UIHingeInteraction`, phased rollout, and Device Hub acceptance |
| [swiftui-iphone-duo](skills/swiftui-iphone-duo/) | Foldable iPhone SwiftUI layout on the iOS 27.1 SDK: container geometry, `NavigationSplitView`, vertical toolbars, `ArrangementView`, reserved regions, `onHingeChange`, state continuity, and Device Hub acceptance |

APIs are taken from Apple’s documentation. Anything that was not on the pages we could retrieve is marked unverified inside the skill. iOS 27.1 symbols were still marked beta on those pages (retrieved 11 October 2026).

### Choose a workflow

- **Existing UIKit app, broken resizing, or migration review:** start with `uikit-app-resizability`. Specify audit-only or implementation scope. Every candidate receives a conclusion: change, retain with a reason, or record a blocker.
- **UIKit Duo-specific APIs, phased rollout, and QA:** use `uikit-iphone-duo` after checking the app's basic sizing and scene assumptions.
- **SwiftUI Duo adaptation and QA:** use `swiftui-iphone-duo` for SwiftUI apps or SwiftUI-owned views inside mixed UIKit/SwiftUI projects.
- **Glass materials and controls:** use `uikit-liquid-glass`.

### Audit an existing project

The resizability skill includes a Python 3 standard-library scanner that reads Swift, Objective-C, plist and build-setting files. It does not modify the app or automatically decide that a match is a defect.

```bash
python3 skills/uikit-app-resizability/scripts/audit.py /path/to/MyApp
python3 skills/uikit-app-resizability/scripts/audit.py /path/to/MyApp --format json --output /tmp/myapp-resizability.json
```

Use a new output filename; the scanner refuses to overwrite existing files. `--exclude 'Vendor/**'` can narrow the scope. File inventory, excluded paths, configuration declarations, candidate locations, and validation states are included. SDK configuration is not resolved by text scanning, and a successful scan is not a compatibility pass. Follow the [skill workflow](skills/uikit-app-resizability/SKILL.md), [task references](skills/uikit-app-resizability/reference.md), and [audit report template](skills/uikit-app-resizability/assets/audit-report-template.md) to review intent and record actual build/runtime evidence.

Apple also provides its own App Resizability skill via `xcrun agent skills export`; use the export matching your installed Xcode when available. This repository provides an original UIKit workflow and supporting tooling, not an archive of Apple's exported text. See [Apple's preparation guide](https://developer.apple.com/iphone-duo/prepare/) and the [source record](ATTRIBUTION.md#app-resizability-workflow).

## Skill previews

> The images in this README are AI-generated promotional illustrations, not screenshots of the demo apps or official Apple product images. Device appearances and UI compositions are conceptual; consult the skills and references for API verification and SDK requirements.

### UIKit Liquid Glass

<a href="skills/uikit-liquid-glass/">
  <img src="assets/uikit-liquid-glass.webp" alt="uikit-liquid-glass — conceptual UIKit glass controls, system bars, and accessibility fallbacks" width="800">
</a>

Glass materials, button configurations, system bars, scroll-edge behavior, and accessibility fallbacks for UIKit.

[Read the skill](skills/uikit-liquid-glass/SKILL.md) · [API reference](skills/uikit-liquid-glass/reference.md)

### UIKit iPhone Duo

<a href="skills/uikit-iphone-duo/">
  <img src="assets/uikit-iphone-duo.webp" alt="uikit-iphone-duo — conceptual adaptive layouts, scene geometry, and reserved regions on a dual-screen device" width="800">
</a>

Adaptive layout guidance covering size classes, scene geometry, reserved regions, arrangements, vertical bars, and hinge interaction.

[Read the skill](skills/uikit-iphone-duo/SKILL.md) · [API reference](skills/uikit-iphone-duo/reference.md)

## Demos

[Demos/UIKitDemo](Demos/UIKitDemo) and [Demos/SwiftUIDemo](Demos/SwiftUIDemo) are small apps that walk the skill rules. Deployment target is iOS 18. iOS 26 symbols use `#available`. iOS 27.1 symbols use the `Debug-27.1` configuration. Its target xcconfig appends `IOS27_1_SDK` to `DEBUG` (Xcode 27.1 SDK only); Swift 6.4 alone cannot distinguish Xcode 27 from Xcode 27.1. Open the `.xcodeproj`, or regenerate it from `project.yml` with XcodeGen. See [Demos/README.md](Demos/README.md).

## Install

Install the pack, or one skill, with the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add kaelinda/ioser-skills

npx skills add kaelinda/ioser-skills --skill uikit-app-resizability
npx skills add kaelinda/ioser-skills --skill uikit-liquid-glass
npx skills add kaelinda/ioser-skills --skill uikit-iphone-duo
npx skills add kaelinda/ioser-skills --skill swiftui-iphone-duo
```

The CLI copies skills into the directories used by Cursor, Claude Code, Codex, and other supported agents.

### Manual copy

```bash
git clone https://github.com/kaelinda/ioser-skills.git
```

Copy the skill folder you need:

| Agent | Destination |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |
| Other agents that read the shared layout | `~/.agents/skills/` |

```bash
cp -R ioser-skills/skills/uikit-liquid-glass ~/.claude/skills/
cp -R ioser-skills/skills/uikit-app-resizability ~/.codex/skills/
cp -R ioser-skills/skills/uikit-iphone-duo ~/.codex/skills/
cp -R ioser-skills/skills/uikit-liquid-glass ~/.cursor/skills/
```

Copy the complete skill directory, including `references/`, `scripts/`, and `assets/` where present. The same complete folders are checked in under `.agents/skills/` so a harness that discovers skills from that path can read them in place. Repository validation checks recursive byte equality and local reference completeness.

Liquid Glass symbols need an SDK that includes iOS 26. Duo symbols need an SDK that includes iOS 27.1. Both UIKit and SwiftUI demo apps are included in [Demos](Demos/README.md).

## Layout

| Path | Purpose |
| --- | --- |
| `skills/<name>/SKILL.md` | Skill entry point and workflow |
| `skills/<name>/reference.md` | Technical reference or task index |
| `skills/uikit-app-resizability/references/` | Five migration tasks and original classification examples |
| `skills/uikit-app-resizability/scripts/audit.py` | Portable, read-only candidate scanner |
| `skills/uikit-app-resizability/assets/` | Audit report template |
| `.agents/skills/<name>/` | Complete installation mirror |
| `scripts/tests/` | Validator and scanner regression tests, including Swift/Objective-C fixtures |
| `Demos/` | UIKit and SwiftUI examples and validation plan |

Run the portable checks from the repository root:

```bash
python3 -B -m unittest discover -s scripts/tests -t scripts/tests
python3 -B scripts/validate_repo.py
```

`SKILL.md` starts with YAML frontmatter (`name`, `description`). The description says what the skill does and when to apply it. Long API notes stay in `reference.md`.

## License

MIT. Copyright (c) 2026 Kaelinda. See [LICENSE](LICENSE).

Sources and what was not copied are listed in [ATTRIBUTION.md](ATTRIBUTION.md).
