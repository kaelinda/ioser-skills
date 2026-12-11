---
name: uikit-iphone-duo
description: >-
  Adapt UIKit apps for a foldable iPhone on the iOS 27.1 SDK using size
  classes, UIWindowScene.Geometry, reserved regions, UIArrangementViewController,
  vertical bars, and UIHingeInteraction. Use when reviewing or building a
  resizable UIViewController layout, a split or overlay arrangement, a vertical
  bar, hinge-driven interaction, or a SwiftUI iPhone Duo migration to UIKit. Verify beta SDK signatures before shipping generated code.
---

# UIKit iPhone Duo

Lay the interface out from the space the scene actually has. Size class, safe area, and reserved regions decide structure. The hinge angle does not.

Pages below were checked on 11 October 2026. iOS 27.1 symbols are marked **beta** on those pages. APIs that were not on the retrieved pages are called out as unverified in [reference.md](reference.md).

## When to use

- The destination is a foldable iPhone, an iOS 27.1 SDK, or a window whose width and height change continuously.
- Work touches a vertical system bar, a primary/secondary arrangement, the fold, or a hinge interaction.
- A SwiftUI Duo screen (`ArrangementView`, reserved regions, `onHingeChange`) is being ported to `UIViewController`; the SwiftUI modifier is documented, but UIKit uses `UIHingeInteraction`.

Do not pull this skill in for Liquid Glass materials alone. Use `uikit-liquid-glass` for `UIGlassEffect` and glass controls.

For an existing app migration, start with `uikit-app-resizability` to review screen assumptions, safe areas and scene lifecycle. Use this skill for Duo-specific APIs, phased rollout, and fold/multitasking QA after that review. For mixed apps, use this skill on UIKit-owned controllers and hosting boundaries, and use `swiftui-iphone-duo` for SwiftUI-owned views. The sibling skills are optional; this package's guidance remains self-contained.

## Core rules

1. **Drive layout from traits and geometry, not from a device name.** Read `traitCollection.horizontalSizeClass` and `verticalSizeClass`. Register with `registerForTraitChanges(_:handler:)` (iOS 17) using `UITraitHorizontalSizeClass` and `UITraitVerticalSizeClass`. Update constraints in the handler or in `updateConstraints` / `viewDidLayoutSubviews`, and keep the handler itself cheap.

2. **Take geometry from the window scene.** `UIWindowScene.effectiveGeometry` is iOS 16 and is the documented replacement for the scene’s own `interfaceOrientation`, which carries an iOS 26 deprecation message pointing at `effectiveGeometry.interfaceOrientation`. Observe geometry with KVO, or implement `windowScene(_:didUpdateEffectiveGeometry:)` (iOS 26). `isInteractivelyResizing` lives on `UIWindowScene.Geometry` (iOS 26). `UIScreen.main` carries an iOS 26 deprecation message: use the screen on `view.window?.windowScene` or a trait such as `displayScale`. Orientation describes scene orientation; **do not select columns or layout modes from orientation**.

3. **Keep content out of reserved regions (iOS 27.1 beta).** Call `UIView.reservedRegions(kind:options:)`. It returns `[UIView.ReservedRegion]` for regions that intersect the view. `UIView.ReservedRegion.Kind.occlusion` is something in front of content, such as a camera. `.division` is where content splits, such as a hinge fold. Each region has `frame` (in the view’s coordinates, including `margins`) and `isActive`. Place controls outside that frame. Pass `.includeInactive` when inactive regions must be included. SwiftUI reads the same kinds from `GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)`. That query is not a `View` modifier. There is no documented `onHingeChange` on `UIView`.

4. **Use `UIArrangementViewController` when two pieces of content should adapt together (iOS 27.1 beta).** Set the primary and secondary controllers with `setViewController(_:for:animated:)` and `.primary` / `.secondary`. Apply `UIArrangementViewController.Arrangement.split` or `.overlay` through `updateArrangement(_:animated:)`. The controller picks a layout from size, size class, and hardware. An overlay can move from stacked layers to side by side when a foldable device folds; `axes(_:)` limits which `UIAxis` values are allowed. Read `state(for:)` for `isHidden`, `splitAxis`, and `zIndex`. Reach the nearest arrangement ancestor with `arrangementViewController`.

5. **Prefer the vertical bar, and opt out only for a stable reason (iOS 27.1 beta).** Override `preferredVerticalBarBehavior`. The default is `.automatic`. Return `.disabled` only for a UI that should keep horizontal bars, such as full-screen playback chrome or a non-scrolling calculator. Do not toggle it as the user navigates or as view state changes. Containers forward `childForPreferredVerticalBarBehavior` (navigation controller to the top child, tab controller to the selected child). After the inputs change, call `setNeedsUpdateOfVerticalBarConfiguration()`. For competing nav/tab items, `UINavigationItem.verticalBarCompressionBehavior` specifies which content compresses first; do not confuse it with a `UIViewController` property.

6. **Read the bar edge from traits.** `traitCollection.verticalBarEdge` is `.leading`, `.trailing`, or `.unspecified` (iOS 27.1 beta). It reports the system’s preferred edge even when a vertical bar is not currently visible, and `.unspecified` where the system never uses one. Register `UITraitCollection.systemTraitsAffectingVerticalBarEdge` to hear about changes. The edge can stay the same even when those traits change. In SwiftUI the matching value is `EnvironmentValues.toolbarVerticalEdge` (`HorizontalEdge?`), read with `@Environment(\.toolbarVerticalEdge)`. It is not a view modifier. `toolbarVerticalBehavior(_:)` is the modifier that lines up with `preferredVerticalBarBehavior`. For a **custom** edge bar, UIKit also provides `UIView.LayoutRegion.bar(onEdge:extent:)` and `UIView.layoutGuide(for:)` (iOS 27.1 beta); do not invent `UIViewController.layoutRegionForBarOnEdge`.

7. **Tell each bar item which axes it can live on (iOS 27.1 beta).** `UIBarButtonItem.axisBehavior` defaults to `.automatic`. `.horizontalOnly` hides the item when no horizontal bar exists. `.verticalPreferred` supports both and prefers the vertical bar when both exist.

8. **Use the hinge for interaction, not for columns (iOS 27.1 beta).** `UIHingeInteraction` conforms to `UIInteraction`. Create it with `init(updateHandler:)`, add it to a view, and read `update.hinge` (`UIHinge?`). There is no `hingeAngle` symbol. Read `UIHinge.angle`, a `CGFloat` in radians. The page says the rate and precision are system policy and can change, and that `status` (`.closed`, `.partiallyOpen`, `.fullyOpen`, `.unknown`) is the right signal when you only need those states. `hinge` is nil when the interaction leaves a hierarchy that supplies updates. Avoid retain cycles in the escaping handler. There is **no** UIKit method named `onHingeChange`. SwiftUI **does** provide `View.onHingeChange(isEnabled:_:)`, passing old/new `DeviceHingeContext` values. `DeviceHinge.angle` is a SwiftUI `Angle`, not `UIHinge.angle`. Use the appropriate framework API; see [reference.md](reference.md).

9. **Compile and run older systems without the 27.1 symbols.** Runtime-check with `#available(iOS 27.1, *)`. **Xcode 27 and Xcode 27.1 both ship Swift 6.4**, so `#if compiler(>=6.4)` cannot identify the iOS 27.1 SDK and will try to compile 27.1 symbols on Xcode 27. Gate those symbols with the custom compilation condition `#if IOS27_1_SDK`. The demo target’s `Debug-27.1` configuration attaches `Demos/Config/IOS27_1.xcconfig` above the project settings, so `DEBUG` and `IOS27_1_SDK` both survive. Use that configuration only with Xcode 27.1 or later. `canImport(UIKit)` is also not a 27.1 test. `#available` handles runtime compatibility, not a missing SDK symbol.

10. **One scene is not the whole device.** Read the `UIWindowScene` attached to the view’s window. Do not cache `UIScreen.main.bounds`. Do not invent a dedicated `UIOuterDisplay` type. For camera capture accessories, use the documented `UISceneAccessory.cameraCapture(sceneConfiguration:)` with `UIViewController.registerSceneAccessory(_:)` (iOS 27.1 beta); the system decides presentation and a capture session must be active.

## SwiftUI to UIKit

| SwiftUI | UIKit | Status |
| --- | --- | --- |
| Size-based layout | `horizontalSizeClass`, `verticalSizeClass`, safe area, Auto Layout | Documented |
| Scene geometry / orientation | `UIWindowScene.effectiveGeometry` | Documented (property iOS 16; orientation replacement message iOS 26) |
| Reserved regions, fold vs occlusion | `GeometryProxy.reservedRegions(...)` maps to `UIView.reservedRegions(kind:options:)` → `[UIView.ReservedRegion]` | iOS 27.1 beta |
| `ArrangementView` split / overlay | `UIArrangementViewController` + `UISplitArrangement` / `UIOverlayArrangement` | iOS 27.1 beta |
| Vertical toolbar / bar edge | `@Environment(\.toolbarVerticalEdge)` (`EnvironmentValues`, not a modifier) maps to `verticalBarEdge`; behavior maps to `preferredVerticalBarBehavior` and `axisBehavior` | iOS 27.1 beta |
| `View.onHingeChange(isEnabled:_:)` | No same-named UIKit method; use `UIHingeInteraction` | Both framework APIs documented (27.1 beta) |
| `CameraCaptureAccessory` | `UISceneAccessory.cameraCapture(sceneConfiguration:)` + `UIViewController.registerSceneAccessory(_:)` | Different framework APIs; both documented (27.1 beta) |

## Review checklist

- [ ] Layout branches on container size, size class, safe area, and reserved regions, not device name, `UIDevice.current.orientation`, `userInterfaceIdiom`, `UIScreen.main.bounds`, or hard-coded display size.
- [ ] Orientation comes from `effectiveGeometry.interfaceOrientation`, not `UIWindowScene.interfaceOrientation`.
- [ ] Trait work goes through `registerForTraitChanges`, including `systemTraitsAffectingVerticalBarEdge` when the bar edge matters.
- [ ] Occlusion and division regions are queried separately, and controls sit outside `frame`.
- [ ] Two-pane UI uses `UIArrangementViewController` rather than a fixed pair of width constraints.
- [ ] `axes(_:)` is set when an arrangement must not use every axis.
- [ ] `preferredVerticalBarBehavior` stays `.automatic` unless the whole experience needs horizontal bars, and it is not flipped per navigation push.
- [ ] Bar items that cannot rotate set `axisBehavior` instead of being removed with one-off frame math; compression priority belongs to `UINavigationItem.verticalBarCompressionBehavior`.
- [ ] Hinge `angle` is not used to choose column count, sidebar visibility, or navigation style. `status` is used for physical interaction only.
- [ ] The handler on `UIHingeInteraction` does not capture `self` strongly.
- [ ] Every iOS 27.1 symbol is inside `#if IOS27_1_SDK` and `#available(iOS 27.1, *)`. Do not use `#if compiler(>=6.4)`.
- [ ] SwiftUI hinge observers use `View.onHingeChange`; UIKit hinge observers use `UIHingeInteraction` (never `UIView.onHingeChange`). Custom bar regions use `UIView.LayoutRegion.bar(onEdge:extent:)` and `view.layoutGuide(for:)`, not an invented view-controller method.

## Additional resources

- API reference & verified signatures: [reference.md](reference.md)
- Migration workflow, strategy trade-offs, state continuity, and phased rollout: [references/migration-workflow.md](references/migration-workflow.md)
- Pre-release acceptance matrix (D01–D10) and verification record template: [references/acceptance-matrix.md](references/acceptance-matrix.md)
- Apple [Prepare your app for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/) and its App Resizability skill (`xcrun agent skills export`); treat this skill as the UIKit-specific supplement.
- Liquid Glass controls on these screens: `uikit-liquid-glass`
