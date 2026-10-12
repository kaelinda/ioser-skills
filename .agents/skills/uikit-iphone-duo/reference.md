# UIKit iPhone Duo reference

Checked against Apple’s UIKit documentation (JSON symbol pages) on 11 October 2026. The iOS version is `introducedAt` from those pages. Corrections below were cross-checked against Apple's current symbol pages and Xcode release notes on 12 October 2026. **Beta** means the iOS platform entry was marked beta. Samples are original.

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

The type overview says the query returns regions that intersect the view whether or not they are currently active. `includeInactive` is also a documented option. If you depend on the default excluding inactive regions, confirm the header in the iOS 27.1 SDK. The ObjC class `UIViewReservedRegion` has an `identifier` (`UIViewReservedRegionIdentifier`). The Swift `UIView.ReservedRegion` is documented as `Identifiable` but the exact Swift identifier member is absent from its topic list retrieved here; confirm its declaration in the shipping SDK before referring to a member by name.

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

### SwiftUI

SwiftUI’s `ReservedRegion` is a separate struct (`frame`, `isActive`, `kind`, `margins`). The query is `GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:) -> [ReservedRegion]`, not a `View` modifier. `kind` is `.division` or `.occlusion`. The third parameter’s concrete type was not copied here; pass `kind` and `options` the way the demo does, and confirm the layout-direction argument in the iOS 27.1 SDK before naming it.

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

`UISplitArrangementViewProperties` and `setViewProperties(_:for:)` were not on the retrieved symbol pages. Do not call them.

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

### Overlay

`UIOverlayArrangement` (Swift struct, iOS 27.1 beta): `init()` and `axes(_ axes: UIAxis) -> UIOverlayArrangement`.

The type overview: an overlay keeps the primary view above the secondary in z-order (a transport over a video surface is the documented example). When the environment changes, including when a foldable device is folded, it can move from layered to side by side. `axes(_:)` restricts that.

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
// The override exists only in the iOS 27.1 SDK. Gate the subclass with
// `#if IOS27_1_SDK`, not `#if compiler(>=6.4)`. See "Availability and compiler guards".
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

`UIVerticalBarCompressionBehavior` (iOS 27.1 beta) describes priority when navigation/toolbar items and tab items share a compact vertical bar. The symbol page lists `.automatic`, `.prefersBarItems`, and `.prefersTabBar`. The documented owner is **`UINavigationItem.verticalBarCompressionBehavior`** (not `UIViewController` or `UINavigationController`). For example, when the new SDK is available:

```swift
if #available(iOS 27.1, *) {
    navigationItem.verticalBarCompressionBehavior = .prefersBarItems
}
```

Use `.automatic` unless the screen has a stable content priority.

SwiftUI’s preferred vertical-bar edge is the environment value `toolbarVerticalEdge` (`HorizontalEdge?` on `EnvironmentValues`). Read it with `@Environment(\.toolbarVerticalEdge)`. It is not a view modifier. `toolbarVerticalBehavior(_:)` is the modifier that corresponds to `preferredVerticalBarBehavior`.

**Correct UIKit API:** `UIView.LayoutRegion.bar(onEdge:extent:)` (iOS 27.1 beta), paired with `view.layoutGuide(for:)` or `view.edgeInsets(for:)`. Objective-C uses the different name `UIViewLayoutRegion.layoutRegionForBarOnEdge:extent:`; do not call `layoutRegionForBarOnEdge` on a Swift `UIViewController`.

```swift
if #available(iOS 27.1, *) {
    let region = UIView.LayoutRegion.bar(onEdge: NSDirectionalRectEdge.leading, extent: 60)
    let guide = view.layoutGuide(for: region)
    _ = guide
}
```

To hide bars on one screen without changing the vertical-bar configuration, the `preferredVerticalBarBehavior` discussion says to use the visibility APIs instead.

## Hinge

There is no UIKit symbol named `onHingeChange` on the pages retrieved. The documented observer is `UIHingeInteraction` (iOS 27.1 beta), which conforms to `UIInteraction`.

| Symbol | Role |
| --- | --- |
| `init(updateHandler: (UIHingeInteraction, UIHingeInteraction.Update) -> Void)` | Handler runs with the initial state and on later updates (hinge changes, or the interaction moves between hierarchies). The closure escapes |
| `isEnabled: Bool` | Turns the interaction on or off |
| `Update.hinge: UIHinge?` | Nil when the interaction leaves a hierarchy that provides hinge updates |
| `UIHinge.angle: CGFloat` | Radians. There is no `hingeAngle` property. Do not depend on a fixed rate or precision |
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

### SwiftUI `onHingeChange` (verified)

Apple documents `View.onHingeChange(isEnabled:_:)`, with an escaping `(DeviceHingeContext, DeviceHingeContext) -> Void` callback. The symbol pages declare `DeviceHingeContext.hinge` as `var hinge: DeviceHinge?` and `DeviceHinge.angle` as `var angle: Angle`. UIKit `UIHinge.angle` is a `CGFloat` in radians. These types must not be mixed.

```swift
@available(iOS 27.1, *)
struct HingeReadout: View {
    @State private var hinge: DeviceHinge?

    var body: some View {
        Text(hinge.map { "Angle: \($0.angle.degrees)°" } ?? "Hinge unavailable")
            .onHingeChange { _, newContext in
                hinge = newContext.hinge
            }
    }
}
```

This sample requires `import SwiftUI` and an **Xcode 27.1 SDK**; runtime availability alone does not make it compile in an older SDK.

### Camera capture scene accessories (UIKit counterpart)

The SwiftUI `CameraCaptureAccessory` is a `SceneAccessoryContent`; the UIKit equivalent capability is **`UISceneAccessory.cameraCapture(sceneConfiguration:)`** plus `UIViewController.registerSceneAccessory(_:)` (iOS 27.1 beta). Provide a `UISceneConfiguration` with a scene delegate, register it on the presenting controller, and use its registration to unregister when appropriate. Presentation is controlled by the system while the app is foregrounded and capture is active. The UIKit *type* is not named `CameraCaptureAccessory`. A camera rotation coordinator is a separate concern, **not** a substitute for a capture accessory.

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

The iOS 27.1 pages do not publish a compiler version. **Apple's Xcode 27 and Xcode 27.1 release notes both list Swift 6.4.** `#if compiler(>=6.4)` therefore **does not** distinguish their SDKs: on Xcode 27 the branch is taken and the 27.1 symbols fail to compile. Gate them with a custom compilation condition, and use `#available` for the runtime check. `#if canImport(UIKit)` does not exclude an older UIKit module that lacks these symbols.

Set the condition from xcconfig files, and only build that configuration with Xcode 27.1 or later. The demos use two layers:

- **Project level**, configurations `Debug` and `Debug-27.1`: `Demos/Config/Debug.xcconfig` sets `SWIFT_ACTIVE_COMPILATION_CONDITIONS = DEBUG`. The project build setting is `$(inherited)`, so it does not replace the file. A literal `DEBUG` in the project editor would.
- **Target level**, configuration `Debug-27.1` only: `Demos/Config/IOS27_1.xcconfig` sets `SWIFT_ACTIVE_COMPILATION_CONDITIONS = $(inherited) IOS27_1_SDK`. A target xcconfig is above the project build setting, so the resolved value is `DEBUG IOS27_1_SDK`. The target build setting stays `$(inherited)`. A literal on the target would override the file and drop `IOS27_1_SDK`.

The shared scheme `UIKitDemo-27.1` / `SwiftUIDemo-27.1` selects `Debug-27.1`. The plain `Debug` scheme does not.

```swift
#if IOS27_1_SDK
if #available(iOS 27.1, *) {
    // symbols from this reference
}
#endif
```

## Migration from SwiftUI Duo code

1. Replace device checks with size class, safe area, and `effectiveGeometry`.
2. Replace fold padding with `reservedRegions(kind: .division)` and camera padding with `.occlusion`.
3. Replace an arrangement view with `UIArrangementViewController`, `UISplitArrangement`, and `UIOverlayArrangement`.
4. Replace a vertical toolbar preference with `preferredVerticalBarBehavior`, per-item `axisBehavior`, and (where necessary) `UINavigationItem.verticalBarCompressionBehavior`.
5. Replace a SwiftUI `onHingeChange` hinge reader with UIKit `UIHingeInteraction`. Keep using it for interaction. Keep using regions and the arrangement for layout.
6. For UIKit camera capture accessories, use `UISceneAccessory.cameraCapture(sceneConfiguration:)` and register it with `UIViewController.registerSceneAccessory(_:)`; capture rotation is a separate API.
7. Put every new symbol in `#available(iOS 27.1, *)`.

## Not confirmed

| Item | Status |
| --- | --- |
| UIKit `onHingeChange` | Not found. Use `UIHingeInteraction` |
| SwiftUI `View.onHingeChange(isEnabled:_:)` | Verified on Apple's `View` symbol page; takes old/new `DeviceHingeContext` |
| `UIViewController.layoutRegionForBarOnEdge` | Not a documented Swift UIKit method; use `UIView.LayoutRegion.bar(onEdge:extent:)` and `UIView.layoutGuide(for:)` |
| Property that sets `UIVerticalBarCompressionBehavior` | Verified: `UINavigationItem.verticalBarCompressionBehavior` |
| `UISplitArrangementViewProperties`, `setViewProperties` | Not on the retrieved pages. Do not call them |
| Swift `ReservedRegion.identifier` | On the ObjC class. Absent from the Swift struct topics retrieved |
| `UIWindowScene.Geometry.systemFrame` on iOS | Page listed Mac Catalyst |
| Outer-display UIKit type | Not found |
| UIKit `CameraCaptureAccessory` | No same-named type; verified `UISceneAccessory.cameraCapture(sceneConfiguration:)` with `registerSceneAccessory(_:)` |
| `#if compiler(>=6.4)` as a 27.1 SDK test | Not valid. Xcode 27 and 27.1 both include Swift 6.4. Use `#if IOS27_1_SDK` |
| `UISheetPresentationController.preferredPlacement` introduction version | Name is listed. Version not retrieved |

## Official pages

- [UIWindowScene.effectiveGeometry](https://developer.apple.com/documentation/uikit/uiwindowscene/effectivegeometry)
- [UIWindowScene.Geometry](https://developer.apple.com/documentation/uikit/uiwindowscene/geometry)
- [windowScene(_:didUpdateEffectiveGeometry:)](https://developer.apple.com/documentation/uikit/uiwindowscenedelegate/windowscene(_:didupdateeffectivegeometry:))
- [UITraitChangeObservable](https://developer.apple.com/documentation/uikit/uitraitchangeobservable-67e94)
- [UIView.ReservedRegion](https://developer.apple.com/documentation/uikit/uiview/reservedregion)
- [reservedRegions(kind:options:)](https://developer.apple.com/documentation/uikit/uiview/reservedregions(kind:options:))
- [GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)](https://developer.apple.com/documentation/swiftui/geometryproxy/reservedregions(kind:options:layoutdirectionbehavior:))
- [toolbarVerticalEdge](https://developer.apple.com/documentation/swiftui/environmentvalues/toolbarverticaledge)
- [UIArrangementViewController](https://developer.apple.com/documentation/uikit/uiarrangementviewcontroller)
- [UISplitArrangement](https://developer.apple.com/documentation/uikit/uisplitarrangement-swift.struct)
- [UIOverlayArrangement](https://developer.apple.com/documentation/uikit/uioverlayarrangement-swift.struct)
- [preferredVerticalBarBehavior](https://developer.apple.com/documentation/uikit/uiviewcontroller/preferredverticalbarbehavior)
- [UIVerticalBarEdge](https://developer.apple.com/documentation/uikit/uiverticalbaredge)
- [UINavigationItem.verticalBarCompressionBehavior](https://developer.apple.com/documentation/uikit/uinavigationitem/verticalbarcompressionbehavior)
- [UIView.LayoutRegion](https://developer.apple.com/documentation/uikit/uiview/layoutregion)
- [UIView.layoutGuide(for:)](https://developer.apple.com/documentation/uikit/uiview/layoutguide(for:))
- [View.onHingeChange(isEnabled:_:)](https://developer.apple.com/documentation/swiftui/view/onhingechange(isenabled:_:))
- [UISceneAccessory.cameraCapture(sceneConfiguration:)](https://developer.apple.com/documentation/uikit/uisceneaccessory/cameracapture(sceneconfiguration:))
- [UIViewController.registerSceneAccessory(_:)](https://developer.apple.com/documentation/uikit/uiviewcontroller/registersceneaccessory(_:))
- [Xcode 27.1 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_1-release-notes)
- [UIBarButtonItem.axisBehavior](https://developer.apple.com/documentation/uikit/uibarbuttonitem/axisbehavior-swift.property)
- [UIVerticalBarCompressionBehavior](https://developer.apple.com/documentation/uikit/uiverticalbarcompressionbehavior)
- [UIHingeInteraction](https://developer.apple.com/documentation/uikit/uihingeinteraction)
- [UIHinge](https://developer.apple.com/documentation/uikit/uihinge)
- [DeviceHinge.angle](https://developer.apple.com/documentation/swiftui/devicehinge/angle)
- [DeviceHingeContext.hinge](https://developer.apple.com/documentation/swiftui/devicehingecontext/hinge)
- [UIVerticalBarCompressionBehavior.prefersBarItems](https://developer.apple.com/documentation/uikit/uiverticalbarcompressionbehavior/prefersbaritems)
- [UIScreen.main](https://developer.apple.com/documentation/uikit/uiscreen/main)

No WWDC session title about iPhone Duo or a foldable iPhone was present in the static WWDC26 video index retrieved, so none is cited. WWDC25 design sessions are listed from `uikit-liquid-glass` when the screen also adopts the system material.
