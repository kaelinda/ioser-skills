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

## iOS 27.1 SDK opt-in

Both Xcode 27 and Xcode 27.1 ship Swift 6.4, so `#if compiler(>=6.4)` is **not** a way to detect the iOS 27.1 SDK. New symbols are behind the custom compilation condition `IOS27_1_SDK`, **only** when building with Xcode 27.1. Runtime paths also use `#available(iOS 27.1, *)`.

Set the condition with `SWIFT_ACTIVE_COMPILATION_CONDITIONS` in [Config/IOS27_1.xcconfig](Config/IOS27_1.xcconfig):

```
SWIFT_ACTIVE_COMPILATION_CONDITIONS = $(inherited) IOS27_1_SDK
```

In Xcode 27.1 or later, assign that file as the configuration’s Configuration File. Do not also set `SWIFT_ACTIVE_COMPILATION_CONDITIONS` on the target: a target-level value overrides the xcconfig. `$(inherited)` keeps conditions such as `DEBUG`. Do not enable the file in Xcode 27 or earlier.

Without the condition, all pages still compile without the 27.1 SDK symbols and display a distinct SDK-required placeholder. On a Mac with Xcode 27.1 and its matching SDK, build from the repository root:

```bash
xcodebuild -project Demos/UIKitDemo/UIKitDemo.xcodeproj -scheme UIKitDemo \
  -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' \
  -xcconfig Demos/Config/IOS27_1.xcconfig CODE_SIGNING_ALLOWED=NO build

xcodebuild -project Demos/SwiftUIDemo/SwiftUIDemo.xcodeproj -scheme SwiftUIDemo \
  -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' \
  -xcconfig Demos/Config/IOS27_1.xcconfig CODE_SIGNING_ALLOWED=NO build
```

For CI, the SDK-27.1 job passes that xcconfig only after checking the installed SDK version. [Apple Xcode 27.1 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_1-release-notes).

## Unverified on purpose

- Apple documents SwiftUI `View.onHingeChange(isEnabled:_:)`; S-D4 implements it behind the explicit SDK flag. UIKit D8 separately observes `UIHingeInteraction`.
- `layer.cornerRadius` ignoring glass is not stated in the docs that were retrieved. G3 uses `cornerConfiguration` and does not claim the layer property is dead.
- Animating `UIVisualEffectView.effect` for `UIGlassEffect` is not documented. G4 replaces the effect when spacing changes and does not claim a morph.
- `UISplitArrangementViewProperties` and `setViewProperties` were not on the retrieved pages. D4 does not call them.
- The documented priority property is `UINavigationItem.verticalBarCompressionBehavior`; D6 sets it on a navigation item.
- Custom Swift UIKit bar layout uses `UIView.LayoutRegion.bar(onEdge:extent:)` and `view.layoutGuide(for:)`; there is no same-named `UIViewController` method.

No sample was copied from conorluddy/LiquidGlassReference or SohrabZ/liquid-glass-skills.
