# ioser-skills

<p align="center">
  <img src="assets/hero.webp" alt="ioser-skills — UIKit Agent Skills, Liquid Glass components, and adaptive dual-screen layout concepts" width="960">
</p>

<p align="center">
  <strong>UIKit Agent Skills for Modern iOS SDKs</strong><br>
  Reusable guidance for Liquid Glass interfaces and adaptive UIKit layouts.
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a><br>
  <a href="#skills">Skills</a> · <a href="#install">Install</a> · <a href="#skill-previews">Previews</a> · <a href="#demos">Demos</a> · <a href="CONTRIBUTING.md">Contributing</a>
</p>

Agent skills for UIKit on current iOS SDKs. Each skill is a `SKILL.md` plus a `reference.md`, in the [Agent Skills](https://agentskills.io) layout.

The two skills here are the UIKit counterparts of `swiftui-liquid-glass` and `swiftui-iphone-duo` in [fwc-swiftui-skills](https://github.com/FloWritesCode/fwc-swiftui-skills). They are original write-ups. They are not a port of that repository’s text.

## Skills

| Skill | Use when |
| --- | --- |
| [uikit-liquid-glass](skills/uikit-liquid-glass/) | Liquid Glass on iOS 26+: `UIGlassEffect`, glass button configurations, bars, scroll-edge effects, accessibility fallbacks |
| [uikit-iphone-duo](skills/uikit-iphone-duo/) | Foldable iPhone layout on the iOS 27.1 SDK: size class, scene geometry, reserved regions, arrangements, vertical bars, `UIHingeInteraction` |

APIs are taken from Apple’s documentation. Anything that was not on the pages we could retrieve is marked unverified inside the skill. iOS 27.1 symbols were still marked beta on those pages (retrieved 11 October 2026).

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

npx skills add kaelinda/ioser-skills --skill uikit-liquid-glass
npx skills add kaelinda/ioser-skills --skill uikit-iphone-duo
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
cp -R ioser-skills/skills/uikit-iphone-duo ~/.codex/skills/
cp -R ioser-skills/skills/uikit-liquid-glass ~/.cursor/skills/
```

The same folders are also checked in under `.agents/skills/` so a harness that discovers skills from that path can read them in place.

Liquid Glass symbols need an SDK that includes iOS 26. Duo symbols need an SDK that includes iOS 27.1. Both UIKit and SwiftUI demo apps are included in [Demos](Demos/README.md).

## Layout

```
ioser-skills/
├── README.md
├── README.zh-CN.md
├── assets/
│   ├── hero.webp
│   ├── uikit-liquid-glass.webp
│   └── uikit-iphone-duo.webp
├── LICENSE
├── ATTRIBUTION.md
├── CONTRIBUTING.md
├── skills/
│   ├── README.md
│   └── <skill-name>/
│       ├── SKILL.md
│       └── reference.md
└── .agents/skills/
    └── <skill-name>/    # same SKILL.md and reference.md
```

`SKILL.md` starts with YAML frontmatter (`name`, `description`). The description says what the skill does and when to apply it. Long API notes stay in `reference.md`.

## License

MIT. Copyright (c) 2026 Kaelinda. See [LICENSE](LICENSE).

Sources and what was not copied are listed in [ATTRIBUTION.md](ATTRIBUTION.md).
