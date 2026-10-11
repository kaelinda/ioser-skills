# UIKit iPhone Duo reference

Checked against Apple’s UIKit documentation (JSON symbol pages) on 11 October 2026. The iOS version is `introducedAt` from those pages. **Beta** means the iOS platform entry was marked beta. Samples are original.

iOS 27.1 types in this file are beta. Ship them behind `#available(iOS 27.1, *)`.

## Traits, scene, and size

Layout reads the current environment. It does not read a constant screen size.

| Symbol | iOS | Notes |
| --- | --- | --- |
| `UITraitCollection.horizontalSizeClass` | 8.0 | `UIUserInterfaceSizeClass` |
| `UITraitCollection.verticalSizeClass` | 8.0 | Same family as horizontal |
| `UITraitCollection.displayScale` | 8.0 | 0 means unspecified. 1, 2, and 3 are the documented non-Retina, Retina, and Super Retina scales |
| `UITraitHorizontalSizeClass` / `UITraitVerticalSizeClass` | 17.0 | Trait types passed to registration |
| `registerForTraitChanges(_:handler:)` | 17.0 | On `UITraitChangeObservable` (`UIView` and `UIViewController` conform). Handler type is `(TraitEnvironment, UITraitCollection) -> Void`. Returns `UITraitChangeRegistration` |
| `UIWindowScene.effectiveGeometry` | 16.0 | `UIWindowScene.Geometry`. KVO-compliant. Documented way to hear about geometry changes |
| `Geometry.interfaceOrientation` | 16.0 | Current orientation for the scene |
| `Geometry.isInteractivelyResizing` | 26.0 | Interactive resize in progress |
| `UIWindowSceneDelegate.windowScene(_:didUpdateEffectiveGeometry:)` | 26.0 | Previous geometry is the second argument. Called when a scene moves between screens |
| `UIWindowScene.interfaceOrientation` | 13.0, deprecation message at 26.0 | Message: use `effectiveGeometry.interfaceOrientation` |
| `UIScreen.main` | 2.0, deprecation message at 26.0 | Message: use a screen from context, for example `view.window.windowScene.screen`, or a trait such as display scale |
| `UITraitCollection.verticalBarEdge` | 27.1 beta | See vertical bars |

`UIScreen.main` and `UIWindowScene.interfaceOrientation` expose `deprecatedAt` plus a message. The platform objects also had `deprecated: false`. Follow the message anyway.

```swift
final class StageController: UIViewController {
    override func viewDidLoad() {
        super.viewDidLoad()
        registerForTraitChanges([
            UITraitHorizontalSizeClass.self,
            UITraitVerticalSizeClass.self
        ]) { (self: Self, _: UITraitCollection) in
            self.relayoutForSizeClass()
        }
    }

    private func relayoutForSizeClass() {
        let horizontal = traitCollection.horizontalSizeClass
        let scale = traitCollection.displayScale
        _ = (horizontal, scale)
        // Update constraints here. Do not read UIScreen.main.bounds.
    }

    func orientation(of view: UIView) -> UIInterfaceOrientation? {
        view.window?.windowScene?.effectiveGeometry.interfaceOrientation
    }
}
```

During an interactive resize, `effectiveGeometry.isInteractivelyResizing` is the iOS 26 flag. Avoid snapping layout in a way that fights that resize.

`Geometry.systemFrame` is documented on Mac Catalyst 16 as the scene frame in system space. It was not listed as an iOS symbol on the page retrieved. Do not use it for iPhone layout unless the SDK you compile shows an iOS availability.

## Reserved regions

`UIView.ReservedRegion` and `reservedRegions(kind:options:)` are iOS 27.1 beta.

The overview describes two kinds:

- **Occlusion** — an element such as a camera, the Dynamic Island, or window controls covers content. Swift static: `Kind.occlusion` (“a camera” on the property page).
- **Division** — content splits, such as at a hinge fold. Swift static: `Kind.division`.

```swift
@MainActor
func reservedRegions(kind: UIView.ReservedRegion.Kind,
                     options: UIView.ReservedRegion.QueryOptions = []) -> [UIView.ReservedRegion]
```

| Member | Role |
| --- | --- |
| `frame: CGRect` | Region in the view’s coordinates, **including** `margins` |
| `margins: UIEdgeInsets` | Margins inside `frame` reserved around the region for interactive content |
| `isActive: Bool` | Whether the region is currently active |
| `Kind.division`, `Kind.occlusion` | The two documented kinds |
| `QueryOptions.includeInactive` | Asks the query to include inactive regions. The default parameter is `[]` |

The type overview says the query returns regions that intersect the view whether or not they are currently active. `includeInactive` is also a documented option. If you depend on the default excluding inactive regions, confirm the header in the iOS 27.1 SDK. The ObjC class `UIViewReservedRegion` has an `identifier` (`UIViewReservedRegionIdentifier`). The Swift struct’s topic list retrieved here did not include `identifier` (**unverified** on the Swift overlay).

```swift
func avoidFoldAndCamera(in view: UIView) {
    guard #available(iOS 27.1, *) else { return }

    let folds = view.reservedRegions(kind: .division)
    let cameras = view.reservedRegions(kind: .occlusion)
    for region in folds + cameras where region.isActive {
        // region.frame already includes margins. Keep tappable
        // controls outside this rectangle in the view's space.
        _ = region.frame
    }
}
```

ObjC names on the same pages: `reservedRegionsOfKind:`, `reservedRegionsOfKind:options:`, `UIViewReservedRegionKind.divisionRegionKind`, `occlusionRegionKind`, `UIViewReservedRegionQueryOptionsIncludeInactive`.

## Arrangements

`UIArrangementViewController` (iOS 27.1 beta) lays out a primary and a secondary view controller from available size, size class, and hardware.

| Symbol | Signature (Swift, as documented) |
| --- | --- |
| `setViewController(_:for:animated:)` | `(UIViewController?, UIArrangementViewController.ViewPlacement, Bool = false)` |
| `viewController(for:)` | Listed on the type page |
| `placement(for:)` | Listed on the type page |
| `updateArrangement(_:animated:)` | Generic over `UIArrangementViewController.Arrangement` |
| `state(for:) -> ViewState?` | Placement in, state out |
| `ViewPlacement.primary`, `.secondary` | The two placements |
| `Arrangement.split` | `UISplitArrangement` default |
| `Arrangement.overlay` | `UIOverlayArrangement` default |
| `arrangementViewController` | Nearest ancestor, on `UIViewController` |

`ViewState` (documented as `UIArrangementViewState` on the class page and `UIArrangementViewController.ViewState` from `state(for:)`): `isHidden`, `splitAxis` (`UIAxis`), `zIndex`.

### Split

`UISplitArrangement` (Swift struct, iOS 27.1 beta):

- `init()`
- `func axes(_ axes: UIAxis) -> UISplitArrangement`
- `Dimension.automatic`, `.intrinsic`, `.absolute(CGFloat)`, `.fractional(CGFloat)` — fraction is the fraction of the container on the ObjC `fractionalDimension:` page
- `DimensionRange()` with settable `minimum`, `preferred`, and `maximum` of type `Dimension`

The arrangement protocol also has:

```swift
var defaultViewProperties: Self.ViewProperties { get }
mutating func setViewProperties(_ properties: Self.ViewProperties,
                                for placement: UIArrangementViewController.ViewPlacement)
```

`ViewProperties` is an associated type. The protocol page does not name the concrete type for `UISplitArrangement`. The ObjC class documents `defaultViewProperties` and `setViewProperties:forPlacement:` using `UISplitArrangementViewProperties`, whose `width` and `height` are `UISplitArrangementDimensionRange` and whose `layoutPriority` is `CGFloat`. Whether the Swift struct’s `ViewProperties` is that class, or a nested Swift type, was **not** spelled out (**unverified** bridging). Build a `DimensionRange` safely; assign it through view properties only after the SDK shows the concrete type.

```swift
func installSplit(primary: UIViewController,
                  secondary: UIViewController) -> UIViewController {
    guard #available(iOS 27.1, *) else {
        // Earlier OS: one child, or a UISplitViewController you already support.
        return primary
    }

    let host = UIArrangementViewController()
    host.setViewController(primary, for: .primary)
    host.setViewController(secondary, for: .secondary)

    let split = UISplitArrangement().axes(.horizontal)
    host.updateArrangement(split, animated: false)
    return host
}
```

A range you can hold until the view-properties type is confirmed:

```swift
if #available(iOS 27.1, *) {
    var range = UISplitArrangement.DimensionRange()
    range.minimum = .absolute(240)
    range.preferred = .fractional(0.4)
    range.maximum = .fractional(0.6)
    _ = range
}
```

### Overlay

`UIOverlayArrangement` (Swift struct, iOS 27.1 beta): `init()` and `axes(_ axes: UIAxis) -> UIOverlayArrangement`.

The type overview: an overlay keeps the primary view above the secondary in z-order (a transport over a video surface is the documented example). When the environment changes, including when a foldable device is folded, it can move from layered to side by side. `axes(_:)` restricts that.

ObjC `UIOverlayArrangementViewProperties.edge` is `NSDirectionalRectEdge`. The same associated-type caveat applies: do not assume the Swift `ViewProperties` type in new code until the header confirms it (**unverified** concrete type).

```swift
if #available(iOS 27.1, *) {
    let overlay = UIOverlayArrangement().axes([.horizontal, .vertical])
    arrangementController.updateArrangement(overlay, animated: true)
    if let primaryState = arrangementController.state(for: .primary) {
        _ = (primaryState.isHidden, primaryState.splitAxis, primaryState.zIndex)
    }
}
```

`UIAxis` is the documented parameter. The option-set literal `[.horizontal, .vertical]` matches that parameter type.

## Vertical bars

| Symbol | iOS | Documented behavior |
| --- | --- | --- |
| `preferredVerticalBarBehavior` | 27.1 beta | Default `.automatic`. `.disabled` keeps horizontal bars and returns the status bar to a horizontal axis. Opt out only for a stable, whole-screen reason. The system animates the reflow and adds or removes the leading or trailing safe-area inset |
| `childForPreferredVerticalBarBehavior` | 27.1 beta | Return a child to defer, or nil to use this controller. Navigation and tab controllers forward to the visible child |
| `setNeedsUpdateOfVerticalBarConfiguration()` | 27.1 beta | Call after inputs to those preferences change |
| `verticalBarEdge` | 27.1 beta | `.leading`, `.trailing`, `.unspecified`. Preferred edge even if the bar is hidden. `.unspecified` where a vertical bar is never used |
| `systemTraitsAffectingVerticalBarEdge` | 27.1 beta | `[UITrait]` to pass to `registerForTraitChanges` |
| `UIBarButtonItem.axisBehavior` | 27.1 beta | `.automatic` (default; system infers axes from the item), `.horizontalOnly` (hidden if there is no horizontal bar), `.verticalPreferred` (both axes, prefers vertical when both bars exist) |

```swift
// The override exists only in the iOS 27.1 SDK. A numeric `#if compiler`
// cutoff was not published; confirm one before using it to hide this subclass
// from older Xcode. See "Availability and compiler guards".
final class PlayerController: UIViewController {
    @available(iOS 27.1, *)
    override var preferredVerticalBarBehavior: UIVerticalBarBehavior {
        .disabled
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        if #available(iOS 27.1, *) {
            registerForTraitChanges(UITraitCollection.systemTraitsAffectingVerticalBarEdge) {
                (self: Self, _: UITraitCollection) in
                self.noteBarEdge(self.traitCollection.verticalBarEdge)
            }
        }
    }

    @available(iOS 27.1, *)
    private func noteBarEdge(_ edge: UIVerticalBarEdge) {
        switch edge {
        case .leading, .trailing, .unspecified:
            break
        default:
            break
        }
    }
}
```

Returning `.disabled` from a playback controller matches the documented example (full-screen video with toolbar controls). Do not change it when playback pauses.

`UIVerticalBarCompressionBehavior` (iOS 27.1 beta) describes which bars stay visible when several bars share a tight space. Cases: `.automatic`, `.prefersBarItems` (keep bar items), `.prefersTabBar` (keep the tab bar). **Unverified:** no property that stores this enum was found on `UIViewController`, `UITabBarController`, or `UINavigationController` pages retrieved. Do not invent `verticalBarCompressionBehavior` as a property name until the header shows it.

**Not found:** `layoutRegionForBarOnEdge` was not on the `UIViewController` symbol list retrieved. Do not call it.

To hide bars on one screen without changing the vertical-bar configuration, the `preferredVerticalBarBehavior` discussion says to use the visibility APIs instead.

## Hinge

There is no UIKit symbol named `onHingeChange` on the pages retrieved. The documented observer is `UIHingeInteraction` (iOS 27.1 beta), which conforms to `UIInteraction`.

| Symbol | Role |
| --- | --- |
| `init(updateHandler: (UIHingeInteraction, UIHingeInteraction.Update) -> Void)` | Handler runs with the initial state and on later updates (hinge changes, or the interaction moves between hierarchies). The closure escapes |
| `isEnabled: Bool` | Turns the interaction on or off |
| `Update.hinge: UIHinge?` | Nil when the interaction leaves a hierarchy that provides hinge updates |
| `UIHinge.angle: CGFloat` | Radians. Do not depend on a fixed rate or precision |
| `UIHinge.status` | `.closed`, `.partiallyOpen`, `.fullyOpen`, `.unknown`. Prefer this over `angle` when those states are enough |

```swift
final class HingeMonitor: UIViewController {
    override func viewDidLoad() {
        super.viewDidLoad()
        guard #available(iOS 27.1, *) else { return }

        let interaction = UIHingeInteraction { [weak self] _, update in
            guard let hinge = update.hinge else { return }
            self?.hingeStatusChanged(hinge.status)
        }
        view.addInteraction(interaction)
    }

    @available(iOS 27.1, *)
    private func hingeStatusChanged(_ status: UIHinge.Status) {
        switch status {
        case .closed, .partiallyOpen, .fullyOpen, .unknown:
            break
        default:
            break
        }
        // Physical response only. Column count stays on size class
        // and reserved division regions.
    }
}
```

### Gap: SwiftUI `onHingeChange`

Documentation paths tried for a SwiftUI `onHingeChange` modifier and an `EnvironmentValues` hinge value returned 404, so this skill does **not** confirm that modifier. Community write-ups use the name. The verified UIKit counterpart for observing hinge state is `UIHingeInteraction` / `UIHinge`, not a method of the same name.

`CameraCaptureAccessory` is a SwiftUI `SceneAccessoryContent` (initializer pages exist). `uikit/cameracaptureaccessory` returned 404. No UIKit stand-in is documented here.

## Sheets

Present with `UISheetPresentationController` (subclass of `UIPresentationController`). `preferredCornerRadius` is iOS 15.0. `prefersEdgeAttachedInCompactHeight` is the size-class hook listed on the sheet page; its introduction version was not re-fetched for this file.

`preferredPlacement` is listed on `UISheetPresentationController`, but the introduction version was **not** retrieved (**unverified** version). Do not assume it is iOS 27.1.

Pair sheet layout with the same traits and reserved regions as the rest of the screen. A sheet does not replace an arrangement for two persistent panes.

## Scenes

Use the `UIWindowScene` on the view’s window for geometry, traits, and the screen. The delegate method above is how a scene reports an effective-geometry change, including a move between screens.

No UIKit symbol for a dedicated outer or cover display was on the pages retrieved (**not found**). Keep per-scene state on that scene’s delegate and view controllers rather than in process-wide screen globals.

## Availability and compiler guards

```swift
func makeRoot(primary: UIViewController, secondary: UIViewController) -> UIViewController {
    guard #available(iOS 27.1, *) else {
        return primary
    }
    let host = UIArrangementViewController()
    host.setViewController(primary, for: .primary)
    host.setViewController(secondary, for: .secondary)
    host.updateArrangement(UISplitArrangement(), animated: false)
    return host
}
```

The iOS 27.1 pages do not publish a compiler version. `#if compiler(>=6.x)` cutoffs copied from blog posts are **unverified** until they match the Xcode that contains this SDK. `#if canImport(UIKit)` does not exclude an older UIKit module that lacks these symbols. Prefer `#available` for runtime behavior, and add a compiler check only after you confirm the number:

```swift
// UNVERIFIED cutoff — replace the version with the compiler that
// ships the iOS 27.1 SDK before relying on this branch.
#if compiler(>=99.0)
if #available(iOS 27.1, *) {
    // symbols from this reference
}
#endif
```

The `99.0` figure is a placeholder so the file does not invent a real cutoff.

## Migration from SwiftUI Duo code

1. Replace device checks with size class, safe area, and `effectiveGeometry`.
2. Replace fold padding with `reservedRegions(kind: .division)` and camera padding with `.occlusion`.
3. Replace an arrangement view with `UIArrangementViewController`, `UISplitArrangement`, and `UIOverlayArrangement`.
4. Replace a vertical toolbar preference with `preferredVerticalBarBehavior` and per-item `axisBehavior`.
5. Replace a hinge reader with `UIHingeInteraction`. Keep using it for interaction. Keep using regions and the arrangement for layout.
6. Leave `CameraCaptureAccessory` in SwiftUI, or drop it, until a UIKit API is confirmed.
7. Put every new symbol in `#available(iOS 27.1, *)`.

## Not confirmed

| Item | Status |
| --- | --- |
| UIKit `onHingeChange` | Not found. Use `UIHingeInteraction` |
| SwiftUI `onHingeChange` | Paths tried returned 404. Unverified here |
| `layoutRegionForBarOnEdge` | Not on the retrieved `UIViewController` topics |
| Property that sets `UIVerticalBarCompressionBehavior` | Enum is documented. The storing property was not found |
| Swift `ViewProperties` concrete type for split and overlay | Associated type only. ObjC property classes exist |
| Swift `ReservedRegion.identifier` | On the ObjC class. Absent from the Swift struct topics retrieved |
| `UIWindowScene.Geometry.systemFrame` on iOS | Page listed Mac Catalyst |
| Outer-display UIKit type | Not found |
| UIKit `CameraCaptureAccessory` | 404 |
| `#if compiler` version for the 27.1 SDK | Not in the symbol pages |
| `UISheetPresentationController.preferredPlacement` introduction version | Name is listed. Version not retrieved |

## Official pages

- [UIWindowScene.effectiveGeometry](https://developer.apple.com/documentation/uikit/uiwindowscene/effectivegeometry)
- [UIWindowScene.Geometry](https://developer.apple.com/documentation/uikit/uiwindowscene/geometry)
- [windowScene(_:didUpdateEffectiveGeometry:)](https://developer.apple.com/documentation/uikit/uiwindowscenedelegate/windowscene(_:didupdateeffectivegeometry:))
- [UITraitChangeObservable](https://developer.apple.com/documentation/uikit/uitraitchangeobservable-67e94)
- [UIView.ReservedRegion](https://developer.apple.com/documentation/uikit/uiview/reservedregion)
- [reservedRegions(kind:options:)](https://developer.apple.com/documentation/uikit/uiview/reservedregions(kind:options:))
- [UIArrangementViewController](https://developer.apple.com/documentation/uikit/uiarrangementviewcontroller)
- [UISplitArrangement](https://developer.apple.com/documentation/uikit/uisplitarrangement-swift.struct)
- [UIOverlayArrangement](https://developer.apple.com/documentation/uikit/uioverlayarrangement-swift.struct)
- [preferredVerticalBarBehavior](https://developer.apple.com/documentation/uikit/uiviewcontroller/preferredverticalbarbehavior)
- [UIVerticalBarEdge](https://developer.apple.com/documentation/uikit/uiverticalbaredge)
- [UIBarButtonItem.axisBehavior](https://developer.apple.com/documentation/uikit/uibarbuttonitem/axisbehavior-swift.property)
- [UIVerticalBarCompressionBehavior](https://developer.apple.com/documentation/uikit/uiverticalbarcompressionbehavior)
- [UIHingeInteraction](https://developer.apple.com/documentation/uikit/uihingeinteraction)
- [UIHinge](https://developer.apple.com/documentation/uikit/uihinge)
- [UIScreen.main](https://developer.apple.com/documentation/uikit/uiscreen/main)

No WWDC session title about iPhone Duo or a foldable iPhone was present in the static WWDC26 video index retrieved, so none is cited. WWDC25 design sessions are listed from `uikit-liquid-glass` when the screen also adopts the system material.
