# Skills

| Skill | Description |
| --- | --- |
| [uikit-app-resizability](uikit-app-resizability/) | Audit and migrate existing Swift/Objective-C UIKit apps with five task guides, a read-only scanner, original examples, and a verification report template |
| [uikit-liquid-glass](uikit-liquid-glass/) | Liquid Glass in UIKit on iOS 26 and later: `UIGlassEffect`, `UIGlassContainerEffect`, glass `UIButton.Configuration`s, bars, scroll-edge effects, and Reduce Transparency / Reduce Motion fallbacks |
| [uikit-iphone-duo](uikit-iphone-duo/) | Foldable-iPhone UIKit on the iOS 27.1 SDK: traits, `UIWindowScene` geometry, reserved regions, split/overlay arrangements, vertical bars, `UIHingeInteraction`, migration workflow, and D01–D10 acceptance matrix |
| [swiftui-iphone-duo](swiftui-iphone-duo/) | Foldable-iPhone SwiftUI on the iOS 27.1 SDK: container geometry, `NavigationSplitView`, vertical toolbars, `ArrangementView`, `GeometryProxy.reservedRegions`, `onHingeChange`, D01–D10 acceptance matrix, and a read-only candidate scanner |

Each directory contains:

- `SKILL.md` — trigger metadata, workflow or rules, and verification requirements
- `reference.md` — API details or a task index, official sources, and verification limits
- Optional `references/`, `scripts/`, and `assets/` — task guides, portable tooling, and templates required by that skill

Start with `uikit-app-resizability` for an existing app migration, then use the Duo or Liquid Glass skill for specialized features. Copy complete directories: all resources are mirrored at [`.agents/skills/`](../.agents/skills/).
