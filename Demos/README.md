# Demos

Two apps, one page per row in the demo map. Code is original. Deployment target is iOS 18.

| App | Pages |
| --- | --- |
| [UIKitDemo](UIKitDemo) | G1–G9 Liquid Glass, D1–D8 iPhone Duo |
| [SwiftUIDemo](SwiftUIDemo) | S-G1–S-G5, S-D1–S-D5 |

Open `UIKitDemo/UIKitDemo.xcodeproj` or `SwiftUIDemo/SwiftUIDemo.xcodeproj`. Each folder also has a `project.yml` if you regenerate with [XcodeGen](https://github.com/yonaskolb/XcodeGen):

```bash
cd Demos/UIKitDemo && xcodegen generate
cd Demos/SwiftUIDemo && xcodegen generate
```

## Versions

Checked against Apple’s documentation on 11 October 2026.

- `UIWindowScene.effectiveGeometry` is **iOS 16**. D1 and S-D1 do not pretend it starts at iOS 26. `windowScene(_:didUpdateEffectiveGeometry:)` and `Geometry.isInteractivelyResizing` are iOS 26. `UIWindowScene.interfaceOrientation` carries an iOS 26 message telling you to use `effectiveGeometry.interfaceOrientation`.
- `onGeometryChange(for:of:action:)` is iOS 16. `containerRelativeFrame(_:alignment:)` is iOS 17. With an iOS 18 deployment target those calls are not wrapped in `#available`.
- Glass button factories `glass()`, `prominentGlass()`, `clearGlass()`, and `prominentClearGlass()` are on the iOS 26 `UIButton.Configuration` pages. G5 uses them. It is not an unverified page.
- SwiftUI `PrimitiveButtonStyle.glass` and `.glassProminent` are iOS 26. The retrieved `buttonStyle(_:)` page only shows a `ButtonStyle` constraint, while the glass styles conform to `PrimitiveButtonStyle`. S-G2 calls `.buttonStyle(.glass)` and says so on screen.
- `safeAreaBar(edge:alignment:spacing:content:)` on the page that was retrieved takes `HorizontalEdge`. S-G4 uses `.leading`. It does not pass `.bottom`.
- Increase Contrast is `UIAccessibility.isDarkerSystemColorsEnabled` (the page’s own description) plus `traitCollection.accessibilityContrast`. G9 also reads Reduce Transparency and Reduce Motion.
- `AVCaptureDevice.RotationCoordinator` is iOS 17. D7 does not start a capture session. `CameraCaptureAccessory` remains SwiftUI-only; no UIKit type was found.

## iOS 27.1 guard

```swift
// TODO: 6.4 is not confirmed by Apple documentation.
#if compiler(>=6.4)
if #available(iOS 27.1, *) {
    // page
} else {
    // placeholder title: Requires Xcode 27.1
}
#else
// placeholder title: Requires Xcode 27.1
#endif
```

`canImport(UIKit)` is not used as a 27.1 test. Replace `6.4` with the compiler that ships in the Xcode that contains the iOS 27.1 SDK.

## Unverified on purpose

- SwiftUI `onHingeChange` was not in the SwiftUI symbol index. S-D4 says so and does not call it. D8 hosts a SwiftUI explanation with `UIHostingController` and, when the guard passes, observes `UIHingeInteraction` instead.
- `layer.cornerRadius` ignoring glass is not stated in the docs that were retrieved. G3 uses `cornerConfiguration` and does not claim the layer property is dead.
- Animating `UIVisualEffectView.effect` for `UIGlassEffect` is not documented. G4 replaces the effect when spacing changes and does not claim a morph.
- Swift `ViewProperties` for split and overlay arrangements was only an associated type. D4 builds a `DimensionRange` and does not call `setViewProperties`.
- `UIVerticalBarCompressionBehavior` has no property on the pages that were fetched. D6 does not assign it.
- `layoutRegionForBarOnEdge` was not found.

No sample was copied from conorluddy/LiquidGlassReference or SohrabZ/liquid-glass-skills.
