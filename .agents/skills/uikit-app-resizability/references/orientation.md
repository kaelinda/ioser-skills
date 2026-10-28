# Orientation and available space

## Find candidates

Inspect orientation reads and landscape/portrait helpers where they affect
constraints, frames, visibility, or navigation structure. Follow macros and helper
calls. Include current orientation APIs: a current API can still answer the wrong
layout question.

## Decide what the branch means

| Meaning | Decision |
| --- | --- |
| Enough horizontal space for a sidebar or columns | Use horizontal size class, or an existing measured content-fit rule. |
| Insufficient vertical space for a tall control | Use vertical size class or the actual container height. |
| The container's shape chooses horizontal versus vertical arrangement | Compare that container's width and height if this preserves the intended behavior. |
| Landscape-left versus landscape-right, capture rotation, motion, or a transform | Retain the actual orientation semantics and inspect the relevant framework's rotation contract. Do not replace with bounds. |
| Application orientation policy, telemetry, or a test deliberately constructing an orientation | Retain unless that behavior is explicitly in scope. |

An interface orientation does not encode the current window aspect ratio. Moving
a layout branch to `effectiveGeometry.interfaceOrientation` changes its source,
not its meaning. Conversely, a width comparison cannot recover a physical turn
direction. Do not reverse a rotation or change camera semantics as a layout fix.

## Apply and update

Read the layout-owning view's current bounds; choose a parent only when the
measurement really belongs to that parent. Run geometry decisions again during
layout. Reevaluate trait-based decisions on relevant trait changes, using the
version-aware strategy in [screen.md](screen.md). Preserve content/view identity
while changing arrangement, so selection, editing, and navigation survive.

Where a non-layout consumer needs scene orientation, trace the attached scene.
`effectiveGeometry` is iOS 16+; preserve and verify the older system path instead
of unconditionally introducing it. Orientation-lock policy is a separate task.

## Verify

Review every branch for its intended axis. Exercise a narrow portrait-shaped
window while the device is landscape, a wide window, and repeated resizes. Test
actual rotation behavior separately if it was touched. Record camera or hardware
scenarios as not run when unavailable.

Sources: [Modernize your UIKit app](https://developer.apple.com/videos/play/wwdc2026/278/),
[effectiveGeometry](https://developer.apple.com/documentation/uikit/uiwindowscene/effectivegeometry),
[Prepare your app for iPhone Duo](https://developer.apple.com/videos/play/tech-talks/111461/).
