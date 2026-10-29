---
name: uikit-liquid-glass
description: >-
  Implement and review Liquid Glass in UIKit on iOS 26 and later with
  UIGlassEffect, UIGlassContainerEffect, UIButton.Configuration glass styles,
  system bars, scroll-edge effects, sheets, and accessibility fallbacks. Use
  when adding or reviewing a glass material, a custom UIVisualEffectView,
  grouped glass, bar-button backgrounds, or a SwiftUI glass migration to
  UIViewController and Auto Layout.
---

# UIKit Liquid Glass

Use the system Liquid Glass material on iOS 26 and later. Do not recreate it with stacked blurs, gradient overlays, or a custom shader when a system control or `UIGlassEffect` already covers the surface.

Symbol pages below were checked against Apple’s documentation on 11 October 2026. If a page did not state a behavior, this skill does not treat that behavior as fact. Longer samples and the unverified list are in [reference.md](reference.md).

## When to use

- The interface needs the iOS 26 material on a custom `UIView`, a button, a bar, a sheet, or content floating over a scroll view.
- An existing blur (`UIBlurEffect`) or opaque bar background should move to the system material, with a fallback for earlier iOS.
- You are reviewing a UIKit port of a SwiftUI glass screen.

Skip this skill for fold, hinge, and vertical-bar layout. That work belongs to `uikit-iphone-duo`.

If an existing app also fails when its window resizes, use `uikit-app-resizability` for the migration audit. Keep those layout changes distinct from material changes.

## Core rules

1. **Let system controls take the material first.** Navigation bars, tab bars, toolbars, sheets, popovers, and standard controls pick up Liquid Glass when the app is built with the current SDK and run on the current OS. Custom backgrounds on those elements can cover the material and the scroll-edge effect. Reset a bar with `configureWithDefaultBackground()` instead of painting a replacement fill.

2. **Build a custom glass surface with `UIGlassEffect` inside `UIVisualEffectView`.** The documented initializer is `init(style:)` with `UIGlassEffect.Style.regular` (standard) or `.clear`. Set `isInteractive` and `tintColor` on the effect. There is no documented `UIGlassEffect(glass:isInteractive:)` initializer.

3. **Put foreground content in `contentView`.** Do not add subviews to the `UIVisualEffectView` itself. Keep the effect view and its ancestors at alpha 1. A mask on the effect view is forwarded inward; a mask on a superview of the effect view fails.

4. **Combine neighboring glass with `UIGlassContainerEffect`.** Host the container in a `UIVisualEffectView`, then nest child `UIVisualEffectView`s that use `UIGlassEffect` in the container’s `contentView`. The container draws those glass elements as one combined effect behind that `contentView`. `spacing` is a `CGFloat` on the container; the symbol page does not define a merge threshold beyond that property.

5. **Round views with `cornerConfiguration` (iOS 26), not by inventing a corner type.** The property is `UIView.cornerConfiguration` of type `UICornerConfiguration`. Build it with `uniformCorners(radius:)`, `capsule(maximumRadius:)`, or the per-corner and per-edge helpers. Radii are `UICornerRadius.fixed(_:)` or `containerConcentric(minimum:)`. Read back a resolved radius with `effectiveRadius(corner:)`. The type is not named `UIViewCornerConfiguration`.

6. **Use the glass button configurations.** `UIButton.Configuration.glass()`, `prominentGlass()`, `clearGlass()`, and `prominentClearGlass()` are iOS 26. Assign the result to `UIButton.configuration` (iOS 15) or pass it to `init(configuration:primaryAction:)`. On earlier systems use an older configuration such as `borderedProminent()`.

7. **Let bar items share one glass background unless the item must stand apart.** `sharesBackground` defaults to sharing. `hidesSharedBackground` opts an item out of the shared glass background. `UIBarButtonItem.Style.prominent` (iOS 26) is for a completing action: that item is not grouped with the others. Both share flags are ignored when the item sits in a `UIBarButtonItemGroup` that contains more than one item.

8. **Shape the scroll edge instead of dimming content with a custom scrim.** `UIScrollView` exposes `topEdgeEffect`, `bottomEdgeEffect`, `leftEdgeEffect`, and `rightEdgeEffect` (iOS 26) as `UIScrollEdgeEffect` (`style`: `automatic`, `soft`, or `hard`; `isHidden`). When controls float over an edge, add a `UIScrollEdgeElementContainerInteraction` to their container, set `scrollView` and `edge`, and add it with `addInteraction(_:)`.

9. **Gate every iOS 26 call.** Wrap new symbols in `if #available(iOS 26.0, *)` (or `iOS 26.1` for `UIPresentationController.backgroundEffect`). Fall back to `UIBlurEffect` (for example `.systemChromeMaterial`, iOS 13) or an opaque fill. Do not deploy a hand-drawn glass look as the fallback.

10. **Honor Reduce Transparency and Reduce Motion.** Standard components adapt when those settings, or the system’s Liquid Glass look, change. For a custom effect, read `UIAccessibility.isReduceTransparencyEnabled` and `isReduceMotionEnabled`, and observe `reduceTransparencyStatusDidChangeNotification` and `reduceMotionStatusDidChangeNotification`. Reduced transparency should replace glass with a solid or otherwise non-translucent surface. The `UIGlassEffect` page does not say the effect object itself switches off automatically.

11. **Extend artwork with `UIBackgroundExtensionView` when content runs under a sidebar or inspector.** Put the real content in its `contentView`. By default the view keeps that content inside the safe area and fills the outer bounds from the content edges.

## SwiftUI to UIKit

| SwiftUI intent | UIKit |
| --- | --- |
| Glass button style | `UIButton.Configuration.glass()` and the prominent / clear variants |
| Custom glass background | `UIVisualEffectView` + `UIGlassEffect(style:)` |
| Glass container that merges neighbors | `UIGlassContainerEffect`, child glass effect views in `contentView` |
| Concentric or capsule corners | `UIView.cornerConfiguration` |
| Toolbar item sharing or leaving the glass group | `sharesBackground`, `hidesSharedBackground`, `Style.prominent` |
| Scroll-edge material | `UIScrollEdgeEffect` and `UIScrollEdgeElementContainerInteraction` |
| Sheet material | System sheet, plus `backgroundEffect` on the presentation controller (iOS 26.1) |

SwiftUI modifier names are not repeated here as verified UIKit symbols. Map by behavior, then use the UIKit type in [reference.md](reference.md).

## Review checklist

- [ ] No custom blur, gradient, or shader stands in for a surface that `UIGlassEffect` or a system bar already provides.
- [ ] `UIGlassEffect` is created with `init(style:)` and hosted by `UIVisualEffectView`.
- [ ] Labels, images, and controls are subviews of `contentView`, and the effect view’s alpha stays at 1.
- [ ] Grouped glass uses `UIGlassContainerEffect` rather than overlapping independent effects that fight each other.
- [ ] Corners use `cornerConfiguration`. A type named `UIViewCornerConfiguration` is not introduced.
- [ ] Buttons use a glass configuration on iOS 26 and an older configuration otherwise.
- [ ] Bar items that must not share glass set `hidesSharedBackground` or `sharesBackground` explicitly; a primary action uses `.prominent` when that is the intended emphasis.
- [ ] Custom bar background images are removed where they would hide the system material.
- [ ] Floating controls over a scrolling edge use `UIScrollEdgeElementContainerInteraction`.
- [ ] iOS 26 and 26.1 symbols are inside `#available`, with a blur or solid fallback.
- [ ] Reduce Transparency replaces custom glass. Reduce Motion does not add extra morphing animation.
- [ ] Claimed APIs that are not in the unverified list were checked against the symbol pages in [reference.md](reference.md).

## Additional resources

- API reference: [reference.md](reference.md)
- [Adopting Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass)
- WWDC25: [Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/), [Build a UIKit app with the new design](https://developer.apple.com/videos/play/wwdc2025/284/), [Get to know the new design system](https://developer.apple.com/videos/play/wwdc2025/356/)
