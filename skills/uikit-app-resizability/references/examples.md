# Original classification examples

## Contents

- [Swift rendering update](#swift-change-a-cached-rendering-value-and-its-update-path)
- [Objective-C asymmetric layout](#objective-c-change-asymmetric-manual-layout)
- [Retained Swift idiom use](#swift-retain-a-non-layout-idiom-use)
- [Retained Objective-C export](#objective-c-retain-an-intentional-fixed-resolution-export)
- [Swift orientation needing context](#swift-context-needed-before-changing-orientation)
- [Objective-C lifecycle needing context](#objective-c-context-needed-before-moving-lifecycle-work)

These small examples illustrate decisions, not a mechanically applicable rewrite.
Imports and surrounding declarations are omitted where stated. They have not been
compiled by this documentation review. Verify the target SDK and build the actual
application before marking a build check passed.

## Swift: change a cached rendering value and its update path

Candidate: a view assigns `layer.borderWidth = 1 / UIScreen.main.scale` once during
setup. The border is stored, so changing the initial expression is insufficient.
An original replacement, using an iOS 17-capable SDK with an older runtime path:

```swift
import UIKit

final class PixelBorderView: UIView {
    override init(frame: CGRect) {
        super.init(frame: frame)
        configureScaleUpdates()
    }

    required init?(coder: NSCoder) {
        super.init(coder: coder)
        configureScaleUpdates()
    }

    private func configureScaleUpdates() {
        if #available(iOS 17.0, *) {
            registerForTraitChanges([UITraitDisplayScale.self]) {
                (view: PixelBorderView, _: UITraitCollection) in
                view.updateBorder()
            }
        }
        updateBorder()
    }

    override func didMoveToWindow() {
        super.didMoveToWindow()
        updateBorder()
    }

    override func traitCollectionDidChange(_ previous: UITraitCollection?) {
        super.traitCollectionDidChange(previous)
        if #available(iOS 17.0, *) { return }
        if previous?.displayScale != traitCollection.displayScale {
            updateBorder()
        }
    }

    private func updateBorder() {
        let scale = traitCollection.displayScale
        guard scale > 0 else { return } // Retry after attachment/trait change.
        layer.borderWidth = 1 / scale
    }
}
```

The deliberate older-system override may produce a deprecation warning in a newer
SDK. Keep it only when the deployment range needs it. Verify both initial and
subsequent rendering; do not assume automatic tracking on iOS 17.

## Objective-C: change asymmetric manual layout

Context: a `UIView` subclass already positions `contentView` manually. The old
calculation uses its left inset for both sides. On an iOS 11+ target:

```objc
- (void)layoutSubviews {
    [super layoutSubviews];
    CGRect contentRect = UIEdgeInsetsInsetRect(self.bounds, self.safeAreaInsets);
    self.contentView.frame = contentRect;
}

- (void)safeAreaInsetsDidChange {
    [super safeAreaInsetsDidChange];
    [self setNeedsLayout];
}
```

This consumes all four physical edges at layout time. `contentView` is an existing
property; do not add manual frames when that view is already owned by Auto Layout.
For directional constraints, use leading/trailing safe-area anchors instead.
Confirm callback availability from the target SDK, and preserve a pre-iOS-11 path
if the application still supports one.

## Swift: retain a non-layout idiom use

```swift
let deviceCategory = UIDevice.current.userInterfaceIdiom
analytics.recordDeviceCategory(deviceCategory)
```

Assume `analytics` intentionally records physical-device classification under an
existing contract. A source match remains a `needs-review` candidate until that
contract is checked; then mark it `retained`. Replacing it with horizontal size
class would change the metric rather than fix a layout.

## Objective-C: retain an intentional fixed-resolution export

```objc
// An established export contract specifies two pixels per output point.
CGFloat outputScale = 2.0;
[exporter renderDocument:document scale:outputScale];
```

The scalar is an output requirement, not a claim about the current window. Keep
it. A rule that bans every scale literal would break this contract.

## Swift: context needed before changing orientation

```swift
if UIDevice.current.orientation == .landscapeLeft {
    captureController.configureLeftRotation()
}
```

The application-defined capture method may require a physical orientation or a
framework-specific rotation coordinate system. Bounds cannot answer that question.
Read its implementation and capture pipeline; retain it if valid, or mark it
`blocked` pending the missing rotation contract. Do not convert it to a wide-view
condition to eliminate the match.

## Objective-C: context needed before moving lifecycle work

```objc
- (void)applicationDidEnterBackground:(UIApplication *)application {
    [self.transferService pauseTransfers];
}
```

`transferService` may be process-wide. Moving this action to every scene's background
callback could pause work while another scene is active. Determine the service's
ownership and policy first; migrate UI state separately from aggregate app work.

## Acceptance for these examples

Static review establishes classification, call paths, and version guards. Build
validation establishes that the changed target compiles. Runtime checks establish
observed behavior during scale/inset changes, capture rotation, or scene activity.
Report each level independently; none can be inferred from the others.
