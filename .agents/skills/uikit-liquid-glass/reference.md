# UIKit Liquid Glass reference

Checked against Apple’s UIKit and Technology Overviews documentation (JSON symbol pages) on 11 October 2026. Versions are the iOS `introducedAt` values from those pages unless noted. Samples are original.

**Unverified** means the name did not appear on the pages retrieved, or the page did not state the behavior. Do not treat those rows as API.

## Hosting a glass effect

`UIGlassEffect` is a `UIVisualEffect` subclass. iOS 26.0. Also iPadOS, Mac Catalyst, and tvOS 26.0.

| Symbol | iOS | Role |
| --- | --- | --- |
| `init(style: UIGlassEffect.Style)` | 26.0 | Documented initializer |
| `Style.regular` | 26.0 | Standard glass |
| `Style.clear` | 26.0 | Clear glass |
| `isInteractive: Bool` | 26.0 | Turns on interactive behavior. The page does not describe the gesture |
| `tintColor: UIColor?` | 26.0 | Tint applied to the glass |

`UIVisualEffectView` (iOS 8):

- `effect: UIVisualEffect?` assigns the effect, including a glass effect.
- `contentView` is where subviews go. Do not add them to the effect view.
- Alpha below 1 on the effect view or an ancestor makes many effects look wrong or disappear, because the effect has to composite with the content behind it.
- Masks set on the effect view are copied onto the internal effect views. A mask on a superview of the effect view throws.
- Snapshot the hosting window or screen, not the effect view alone. The effect depends on the window.

The `UIGlassEffect` and `UIVisualEffectView` pages retrieved do **not** say that assigning `effect` inside `UIView.animate` animates glass. Treat animated show and hide as unverified for this effect. A practical approach that stays on documented properties is to swap or clear `effect` when the surface should appear or disappear, and to skip extra motion when Reduce Motion is on.

```swift
func makeGlassPanel(tint: UIColor?) -> UIView {
    guard #available(iOS 26.0, *) else {
        let blur = UIBlurEffect(style: .systemChromeMaterial)
        return UIVisualEffectView(effect: blur)
    }

    let glass = UIGlassEffect(style: .regular)
    glass.isInteractive = true
    glass.tintColor = tint

    let panel = UIVisualEffectView(effect: glass)
    panel.cornerConfiguration = .uniformCorners(radius: .fixed(24))

    let title = UILabel()
    title.text = "Details"
    title.translatesAutoresizingMaskIntoConstraints = false
    panel.contentView.addSubview(title)
    NSLayoutConstraint.activate([
        title.leadingAnchor.constraint(equalTo: panel.contentView.leadingAnchor, constant: 16),
        title.trailingAnchor.constraint(equalTo: panel.contentView.trailingAnchor, constant: -16),
        title.centerYAnchor.constraint(equalTo: panel.contentView.centerYAnchor)
    ])
    return panel
}
```

`UIBlurEffect.Style.systemChromeMaterial` is iOS 13.0. Use it only as the pre-glass fallback.

## Grouped glass

`UIGlassContainerEffect` (iOS 26.0) renders multiple glass elements as one combined effect. Nest `UIVisualEffectView`s that use `UIGlassEffect` in the container effect view’s `contentView`. The combined glass is drawn behind that `contentView`.

| Symbol | iOS | Role |
| --- | --- | --- |
| `UIGlassContainerEffect.spacing` | 26.0 | `CGFloat` get/set. No further unit or threshold is documented on the property page |

```swift
@available(iOS 26.0, *)
func makeGlassCluster() -> UIVisualEffectView {
    let containerEffect = UIGlassContainerEffect()
    containerEffect.spacing = 12

    let container = UIVisualEffectView(effect: containerEffect)
    let chip = UIVisualEffectView(effect: UIGlassEffect(style: .clear))
    chip.translatesAutoresizingMaskIntoConstraints = false
    container.contentView.addSubview(chip)
    NSLayoutConstraint.activate([
        chip.topAnchor.constraint(equalTo: container.contentView.topAnchor, constant: 8),
        chip.leadingAnchor.constraint(equalTo: container.contentView.leadingAnchor, constant: 8),
        chip.widthAnchor.constraint(equalToConstant: 88),
        chip.heightAnchor.constraint(equalToConstant: 44)
    ])
    return container
}
```

## Corners

`UIView.cornerConfiguration` is iOS 26.0 (`UICornerConfiguration`). Squared corners are the default, so a configuration is only required when the corners should change.

| API | iOS | Notes |
| --- | --- | --- |
| `UICornerConfiguration.uniformCorners(radius:)` | 26.0 | Same radius on every corner |
| `capsule(maximumRadius: Double? = nil)` | 26.0 | Capsule, optionally capped |
| `corners(radius:)` and the four-radius variant | 26.0 | Independent corners |
| `uniformEdges` / `uniformTopRadius` / left / right / bottom helpers | 26.0 | Mixed edges |
| `UICornerRadius.fixed(_: Double)` | 26.0 | Constant points |
| `UICornerRadius.containerConcentric(minimum: CGFloat? = nil)` | 26.0 | Concentric to the container, with an optional floor |
| `UIView.effectiveRadius(corner: UIRectCorner) -> CGFloat` | 26.0 | Resolved radius in points. From `layoutSubviews`, `updateConstraints`, or `draw(_:)`, UIKit invalidates automatically when it changes. Several corners at once return the maximum |

```swift
if #available(iOS 26.0, *) {
    panel.cornerConfiguration = .capsule(maximumRadius: 28)
    let radius = panel.effectiveRadius(corner: .allCorners)
    _ = radius
}
```

Whether `layer.cornerRadius` still clips a glass effect view is **not** stated on the `UIGlassEffect` or `cornerConfiguration` pages. Prefer `cornerConfiguration` for iOS 26 views. Do not claim the layer property is ignored unless you have checked the current SDK.

## Buttons

Glass factories on `UIButton.Configuration`, iOS 26.0 (tvOS discussion: the style uses Liquid Glass whether or not the button is focused):

- `glass()`
- `prominentGlass()`
- `clearGlass()`
- `prominentClearGlass()`

Apply with `configuration` (iOS 15.0) or `init(configuration:primaryAction:)` (iOS 15.0). `title`, `image`, `baseForegroundColor`, and `cornerStyle` are iOS 15 properties of the configuration.

```swift
func makePrimaryButton() -> UIButton {
    if #available(iOS 26.0, *) {
        var config = UIButton.Configuration.prominentGlass()
        config.title = "Save"
        return UIButton(configuration: config)
    }
    var config = UIButton.Configuration.borderedProminent()
    config.title = "Save"
    return UIButton(configuration: config)
}
```

`borderedProminent()` is listed next to the glass factories on `UIButton.Configuration`. This reference does not restate an introduction version for it; use it as the pre-iOS 26 prominent control.

## Bars and bar items

From [Adopting Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass): standard bars, sheets, popovers, and controls adopt the material, and a custom background can cover Liquid Glass or the scroll-edge effect. Remove those custom backgrounds and let the system choose the bar fill.

`UIBarAppearance.configureWithDefaultBackground()`, `configureWithOpaqueBackground()`, and `configureWithTransparentBackground()` are iOS 13.0. Each replaces earlier appearance values. `configureWithDefaultBackground()` is the reset that keeps the system material eligible. The appearance pages do not document a separate “glass background” method.

`UINavigationBar` appearance hooks include `standardAppearance`, `compactAppearance`, `scrollEdgeAppearance`, and `compactScrollEdgeAppearance`. `UITabBar` documents `standardAppearance` and `scrollEdgeAppearance`. `UIToolbar` documents `scrollEdgeAppearance` and `compactScrollEdgeAppearance`.

Bar button items (iOS 26.0):

| Symbol | Default | Documented behavior |
| --- | --- | --- |
| `sharesBackground` | `true` | When `false`, the item is not visually grouped with other items. Ignored inside a multi-item `UIBarButtonItemGroup` |
| `hidesSharedBackground` | `false` | When `true`, the shared background (the page says this typically uses the glass effect) is not drawn, and the item is not grouped. Same group exception |
| `Style.prominent` | — | A completing or finalizing action. Not grouped, with extra emphasis for the context |

```swift
let done = UIBarButtonItem(title: "Done", primaryAction: UIAction { _ in })
if #available(iOS 26.0, *) {
    done.style = .prominent
}

let filter = UIBarButtonItem(title: "Filter", primaryAction: UIAction { _ in })
if #available(iOS 26.0, *) {
    filter.hidesSharedBackground = true
}
navigationItem.rightBarButtonItems = [done, filter]
```

The initializer used above is `init(title:image:primaryAction:menu:)` (iOS 14.0). `image` and `menu` default to nil, so the call site can pass `title` and `primaryAction` only. The style and share flags are the iOS 26 behavior to review.

## Scroll edge

| Symbol | iOS |
| --- | --- |
| `UIScrollView.topEdgeEffect`, `bottomEdgeEffect`, `leftEdgeEffect`, `rightEdgeEffect` | 26.0 |
| `UIScrollEdgeEffect.style` | 26.0 |
| `UIScrollEdgeEffect.Style.automatic`, `.soft`, `.hard` | 26.0 |
| `UIScrollEdgeEffect.isHidden` | 26.0 |
| `UIScrollEdgeElementContainerInteraction` | 26.0 |
| `edge: UIRectEdge`, `scrollView: UIScrollView?` | 26.0 |

The interaction conforms to `UIInteraction`. Add it to the container that overlays the scroll edge. Descendants that should cut the edge shape (labels, images, glass views, controls) do so automatically. The class overview describes this for a container of buttons along the bottom edge.

```swift
func attachBottomBar(_ bar: UIView, over scrollView: UIScrollView) {
    guard #available(iOS 26.0, *) else { return }
    let interaction = UIScrollEdgeElementContainerInteraction()
    interaction.scrollView = scrollView
    interaction.edge = .bottom
    bar.addInteraction(interaction)
}
```

`addInteraction(_:)` takes `any UIInteraction`.

## Sheets and presentations

`UISheetPresentationController` subclasses `UIPresentationController`. Detents, the grabber, and `preferredCornerRadius` (`CGFloat?`, iOS 15.0, nil by default, only the front sheet in a stack) are the sheet API. Do not invent a glass-specific sheet corner type; iOS 26 corners on ordinary views use `cornerConfiguration`.

`UIPresentationController.backgroundEffect: UIVisualEffect?` is iOS 26.1 (iPadOS and Mac Catalyst 26.1). A sheet can use it because it is a presentation controller. The property page does not show a sample; assign a `UIGlassEffect` only inside an iOS 26.1 availability check.

```swift
func presentNotes(_ notes: UIViewController, from presenter: UIViewController) {
    notes.modalPresentationStyle = .pageSheet
    if let sheet = notes.sheetPresentationController {
        sheet.detents = [.medium(), .large()]
        sheet.prefersGrabberVisible = true
    }
    if #available(iOS 26.1, *) {
        let glass = UIGlassEffect(style: .regular)
        notes.presentationController?.backgroundEffect = glass
    }
    presenter.present(notes, animated: true)
}
```

`modalPresentationStyle`, detents, and `prefersGrabberVisible` predate Liquid Glass. They are included so the iOS 26.1 effect has a real sheet to attach to.

## Background extension

`UIBackgroundExtensionView` (iOS 26.0) extends content to its own bounds, including under a sidebar or inspector. `contentView` is placed in the safe area by default. `automaticallyPlacesContentView` changes that placement. The fill outside the safe area is generated from the content edges.

## Accessibility and motion

| Symbol | iOS |
| --- | --- |
| `UIAccessibility.isReduceTransparencyEnabled` | 8.0 |
| `UIAccessibility.isReduceMotionEnabled` | 8.0 |
| `UIAccessibility.reduceTransparencyStatusDidChangeNotification` | 8.0 |
| `UIAccessibility.reduceMotionStatusDidChangeNotification` | 8.0 |

The adopting article says translucency and fluid motion adapt to the chosen Liquid Glass look and to accessibility settings that reduce transparency or motion, and that standard components follow those settings. For custom glass, branch on the flags yourself. The symbol pages do not promise that a `UIGlassEffect` you created turns into an opaque fill on its own.

```swift
func effectForPanel() -> UIVisualEffect? {
    if UIAccessibility.isReduceTransparencyEnabled {
        return nil
    }
    if #available(iOS 26.0, *) {
        return UIGlassEffect(style: .regular)
    }
    return UIBlurEffect(style: .systemChromeMaterial)
}
```

When the effect is nil, give `contentView` an opaque background color so the panel still reads as a surface. Observe the transparency notification and rebuild the effect when the setting changes. If Reduce Motion is on, do not add your own scale or morph animation around the material.

## Availability

```swift
if #available(iOS 26.0, *) {
    // UIGlassEffect, glass button configurations, cornerConfiguration,
    // scroll-edge effect, UIBackgroundExtensionView, bar share flags
} else {
    // UIBlurEffect or an opaque UIView
}

if #available(iOS 26.1, *) {
    // UIPresentationController.backgroundEffect
}
```

`canImport(UIKit)` does not distinguish iOS 26 from earlier SDKs. These Liquid Glass symbols are not beta on the pages above. A `#if compiler` cutoff is not required for them and was not published on the symbol pages.

## SwiftUI migration

Port the behavior, not the modifier name.

| If the SwiftUI screen… | In UIKit… |
| --- | --- |
| Uses a glass button | `UIButton.Configuration` glass factories |
| Draws a glass shape behind custom content | `UIVisualEffectView` + `UIGlassEffect` + Auto Layout in `contentView` |
| Merges nearby glass | `UIGlassContainerEffect` |
| Matches a container’s corner radius | `UICornerRadius.containerConcentric(minimum:)` |
| Relies on the navigation or tab bar material | Keep the system bar; delete custom background images |
| Tints or emphasizes one toolbar action | `Style.prominent` or `hidesSharedBackground` |

There is no UIKit task in this skill that needs a SwiftUI `glassEffect` modifier name to compile.

## Not in the retrieved docs

| Claim | Status |
| --- | --- |
| `UIGlassEffect(glass:isInteractive:)` | Not a documented initializer. Use `init(style:)` and set `isInteractive` |
| `UIViewCornerConfiguration` | Not the documented type. Use `UICornerConfiguration` |
| Parameterless `UIGlassEffect()` as the public way to build glass | Topic list documents `init(style:)` only |
| `layer.cornerRadius` no longer affects glass | Not stated. Unverified |
| Assigning `effect` inside an animation block animates `UIGlassEffect` | Not stated. Unverified |
| `UIGlassEffect` automatically becomes opaque under Reduce Transparency | Not stated. Handle it in app code |
| A numeric `#if compiler(>=…)` that means “iOS 26 SDK” | Not stated |

## Official pages

- [UIGlassEffect](https://developer.apple.com/documentation/uikit/uiglasseffect)
- [UIGlassContainerEffect](https://developer.apple.com/documentation/uikit/uiglasscontainereffect)
- [UIVisualEffectView](https://developer.apple.com/documentation/uikit/uivisualeffectview)
- [UIView.cornerConfiguration](https://developer.apple.com/documentation/uikit/uiview/cornerconfiguration-7l0ja)
- [UICornerConfiguration](https://developer.apple.com/documentation/uikit/uicornerconfiguration-swift.struct)
- [UIButton.Configuration.glass()](https://developer.apple.com/documentation/uikit/uibutton/configuration-swift.struct/glass())
- [UIBarButtonItem.hidesSharedBackground](https://developer.apple.com/documentation/uikit/uibarbuttonitem/hidessharedbackground)
- [UIBarButtonItem.sharesBackground](https://developer.apple.com/documentation/uikit/uibarbuttonitem/sharesbackground)
- [UIBarButtonItem.Style.prominent](https://developer.apple.com/documentation/uikit/uibarbuttonitem/style-swift.enum/prominent)
- [UIScrollEdgeElementContainerInteraction](https://developer.apple.com/documentation/uikit/uiscrolledgeelementcontainerinteraction)
- [UIScrollEdgeEffect](https://developer.apple.com/documentation/uikit/uiscrolledgeeffect)
- [UIBackgroundExtensionView](https://developer.apple.com/documentation/uikit/uibackgroundextensionview)
- [UIPresentationController.backgroundEffect](https://developer.apple.com/documentation/uikit/uipresentationcontroller/backgroundeffect)
- [Adopting Liquid Glass](https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass)

WWDC25 sessions whose pages returned those titles: [219 Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/), [284 Build a UIKit app with the new design](https://developer.apple.com/videos/play/wwdc2025/284/), [323 Build a SwiftUI app with the new design](https://developer.apple.com/videos/play/wwdc2025/323/), [356 Get to know the new design system](https://developer.apple.com/videos/play/wwdc2025/356/).

The Human Interface Guidelines materials URL responded, but the static HTML did not include the article body, so this reference does not quote HIG text: [Materials](https://developer.apple.com/design/human-interface-guidelines/materials).
