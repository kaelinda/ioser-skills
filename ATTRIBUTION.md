# Attribution

The skills in this repository were written for UIKit from Apple’s documentation. Other repositories were used to decide scope and to find symbol names worth looking up. Their prose and samples were not copied.

Documentation pages were retrieved on 11 October 2026. Links are listed in each skill’s `reference.md`.

## Official documentation

Apple’s developer documentation, Technology Overviews, and WWDC session pages. Copyright Apple Inc. This repository paraphrases behavior and links to the pages. It does not reproduce Apple’s articles or sample code.

Used in particular:

- [Adopting Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass)
- UIKit symbol pages for `UIGlassEffect`, `UIGlassContainerEffect`, `UIVisualEffectView`, `UICornerConfiguration`, `UIButton.Configuration` glass factories, bar button share flags, scroll-edge effects, `UIBackgroundExtensionView`, `UIPresentationController.backgroundEffect`, `UIWindowScene` geometry, trait registration, `UIView.ReservedRegion`, `UIArrangementViewController`, `UISplitArrangement`, `UIOverlayArrangement`, vertical bar behavior, `UIBarButtonItem.axisBehavior`, `UIHingeInteraction`, and `UIHinge`
- WWDC25 session pages whose titles were confirmed in the HTML: [219 Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/), [284 Build a UIKit app with the new design](https://developer.apple.com/videos/play/wwdc2025/284/), [323 Build a SwiftUI app with the new design](https://developer.apple.com/videos/play/wwdc2025/323/), [356 Get to know the new design system](https://developer.apple.com/videos/play/wwdc2025/356/)

The Human Interface Guidelines [Materials](https://developer.apple.com/design/human-interface-guidelines/materials) URL responded, but the static HTML did not include the article body. No HIG text is quoted.

The static WWDC26 video index that was retrieved did not list an iPhone Duo or foldable-iPhone session, so none is cited.

## Community repositories

These informed which topics to cover. They are not the source of the wording or the samples.

| Repository | License checked | How it was used |
| --- | --- | --- |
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

## Not used as sources

- [conorluddy/LiquidGlassReference](https://github.com/conorluddy/LiquidGlassReference) has no license. Nothing from it is included.
- [SohrabZ/liquid-glass-skills](https://github.com/SohrabZ/liquid-glass-skills) describes itself as derived from that unlicensed reference and says reuse needs the original author’s permission. Nothing from it is included.
