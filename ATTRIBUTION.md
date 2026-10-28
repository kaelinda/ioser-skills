# Attribution

The skills in this repository were written for UIKit from Apple’s documentation. Other repositories were used to decide scope and to find symbol names worth looking up. Their prose and samples were not copied.

The initial Liquid Glass and Duo documentation pass was on 11 October 2026. The resizability workflow was checked on 28 October 2026. Links and verification scope are listed in each skill’s references.

## Official documentation

Apple’s developer documentation, Technology Overviews, and WWDC session pages. Copyright Apple Inc. This repository paraphrases behavior and links to the pages. It does not reproduce Apple’s articles or sample code.

Used in particular:

- [Adopting Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass)
- UIKit symbol pages for `UIGlassEffect`, `UIGlassContainerEffect`, `UIVisualEffectView`, `UICornerConfiguration`, `UIButton.Configuration` glass factories, bar button share flags, scroll-edge effects, `UIBackgroundExtensionView`, `UIPresentationController.backgroundEffect`, `UIWindowScene` geometry, trait registration, `UIView.ReservedRegion`, `UIArrangementViewController`, `UISplitArrangement`, `UIOverlayArrangement`, vertical bar behavior, `UIBarButtonItem.axisBehavior`, `UIHingeInteraction`, and `UIHinge`
- WWDC25 session pages whose titles were confirmed in the HTML: [219 Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/), [284 Build a UIKit app with the new design](https://developer.apple.com/videos/play/wwdc2025/284/), [323 Build a SwiftUI app with the new design](https://developer.apple.com/videos/play/wwdc2025/323/), [356 Get to know the new design system](https://developer.apple.com/videos/play/wwdc2025/356/)

The Human Interface Guidelines [Materials](https://developer.apple.com/design/human-interface-guidelines/materials) URL responded, but the static HTML did not include the article body. No HIG text is quoted.

The static WWDC26 index retrieved during the initial pass did not list an iPhone Duo session. The later resizability pass independently confirmed the official preparation guide and talks listed below.

## Community repositories

These informed which topics to cover. They are not the source of the wording or the samples.

| Repository | License checked | How it was used |
| --- | --- | --- |
| [funsiyuan/iPhone-Duo-Skill-apple-app-resizability](https://github.com/funsiyuan/iPhone-Duo-Skill-apple-app-resizability) | No `LICENSE` at the reviewed commit; README disclaims an independent license grant for the Xcode-derived content. | Task decomposition, semantic classification, invalidation review and coverage accounting informed the original resizability workflow. No prose, code, assets or exported Apple skill files were copied. See the pinned source record below. |
| [FloWritesCode/fwc-swiftui-skills](https://github.com/FloWritesCode/fwc-swiftui-skills) | MIT | Directory layout (`skills/<name>/SKILL.md` + `reference.md`, mirrored under `.agents/skills/`) and the SwiftUI skill pair these UIKit skills correspond to. Text was not copied. |
| [YordiLorenzo/liquid-glass-skills](https://github.com/YordiLorenzo/liquid-glass-skills) | MIT (Yordi de Kleijn) | Scope for UIKit glass topics. Not copied. |
| [DanielJamesTronca/apple-liquid-glass-skill](https://github.com/DanielJamesTronca/apple-liquid-glass-skill) | MIT | Scope. Not copied. |
| [DanielJamesTronca/apple-iphone-duo-skill](https://github.com/DanielJamesTronca/apple-iphone-duo-skill) | MIT | Scope. Not copied. |
| [2dubu/liquid-glass](https://github.com/2dubu/liquid-glass) | Apache-2.0 | Topic list only. No text, code, or assets were reused, so that project’s `NOTICE` is not included. |
| [hechen/iphone-duo-skills](https://github.com/hechen/iphone-duo-skills) | MIT | Scope for Duo topics. Not copied. |
| [alexey1312/iPhone-Duo-Agent-Skill](https://github.com/alexey1312/iPhone-Duo-Agent-Skill) | MIT | Candidate UIKit symbol names, then checked against Apple’s docs. Not copied. |
| [sven-ericmolzahn/iphone-duo-skill](https://github.com/sven-ericmolzahn/iphone-duo-skill) | MIT | Scope. Measured figures from that repo are not repeated here. |
| [mirzaaghazadeh/iphone-duo-skills](https://github.com/mirzaaghazadeh/iphone-duo-skills) | LICENSE file states MIT. GitHub has reported NOASSERTION, likely because of an extra trademark notice. | Scope only. Not copied. |
| [artemnovichkov/iPhone-Duo-by-Examples](https://github.com/artemnovichkov/iPhone-Duo-by-Examples) | MIT | SwiftUI examples used as a topic checklist. Not copied. |

## App resizability workflow

Reviewed on **28 October 2026** against community snapshot [`088c4b5f9e5bc30c33e368eb181655e34b90e9f3`](https://github.com/funsiyuan/iPhone-Duo-Skill-apple-app-resizability/tree/088c4b5f9e5bc30c33e368eb181655e34b90e9f3). Its README describes the content as a nonofficial Xcode 27.1 snapshot. We did not independently compare it byte for byte with an installed Xcode export, and its attribution does not establish permission to redistribute Apple's original files.

| Referenced material | Idea considered | Original implementation in this repository |
| --- | --- | --- |
| `SKILL.md`: task registry, prerequisites and coverage workflow | Separate configuration review, semantic review and file coverage | A scoped audit/implementation workflow with explicit changed, retained or blocked conclusions; no requirement to create a diff for valid code |
| `references/uiscreen-task.md` | Review the consuming context and cached outputs together | Original Swift/Objective-C guidance, candidate rules and regressions; version-aware update paths |
| `references/orientation-task.md` and `references/idiom-task.md` | Classify layout intent before selecting a replacement | Explicit retain examples for telemetry, recording and product behavior |
| `references/safe-area-task.md` | Review local ownership, asymmetry and changing insets | Original local-layout examples and a manual behavior checklist |
| `references/scene-lifecycle-task.md` | Separate process initialization from scene UI work | Configuration and lifecycle review with URL/user-activity routing and multi-window scope stated separately |

Technical behavior is checked against Apple, not inferred from the community snapshot:

- [Three steps to make your app shine on iPhone Duo](https://developer.apple.com/iphone-duo/prepare/): available-space layout, dynamic updates, testing, and the official `xcrun agent skills export` command.
- [Prepare your app for iPhone Duo](https://developer.apple.com/videos/play/tech-talks/111461/): local scene context, asymmetric safe areas, standard navigation and Device Hub testing.
- [Modernize your UIKit app](https://developer.apple.com/videos/play/wwdc2026/278/): app modernization and scene resizing.
- [TN3192](https://developer.apple.com/documentation/technotes/tn3192-migrating-your-app-from-the-deprecated-uirequiresfullscreen-key): full-screen compatibility and discrete resizing depend on OS, build SDK and both full-screen configuration keys. The community snapshot's blanket statement that iOS 27 ignores `UIRequiresFullScreen` is not used.
- [Transitioning to the UIKit scene-based life cycle](https://developer.apple.com/documentation/uikit/transitioning-to-the-uikit-scene-based-life-cycle): scene wiring and the SDK-qualified lifecycle requirement. Adopting scenes is distinct from enabling multiple simultaneous windows.

The scanner, report template, regression fixtures and state-preservation demos are newly written project code. The snapshot contains no scanner or test system that was imported here. This repository's MIT license applies to its original content; it does not grant rights to Apple's exported skill text. Prefer an export from the installed Xcode for the official skill and record that Xcode version separately.

## Not used as sources

- [conorluddy/LiquidGlassReference](https://github.com/conorluddy/LiquidGlassReference) has no license. Nothing from it is included.
- [SohrabZ/liquid-glass-skills](https://github.com/SohrabZ/liquid-glass-skills) describes itself as derived from that unlicensed reference and says reuse needs the original author’s permission. Nothing from it is included.
