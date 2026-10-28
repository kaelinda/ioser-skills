# Safe area, content, and keyboard layout

## Find candidates and establish intent

Inspect fixed bar/notch offsets, mirrored horizontal insets, startup-time inset
reads, window-level insets used for child layout, and keyboard-frame arithmetic.
Literal numbers may be padding, typography, or minimum touch sizes: do not change
them until their role is clear. A background intentionally extending to the view's
edges is valid; its interactive content may need separate safe-area constraints.

## Make the local layout responsive

- Prefer the current container's safe-area guide for its content. A child or sheet
  may have different insets from its window or parent.
- In manual layout, read current insets when laying out. Account for each edge
  separately; subtracting left and right from one available width is valid.
- Keep physical left/right separate from semantic leading/trailing. Use guide
  anchors for directional constraints and test right-to-left presentation.
- Avoid caching a one-time inset as permanent geometry. If an existing cache is
  necessary, prove its invalidation and all consumers; deletion is not a rule in
  itself. A not-yet-visible view can report no obstruction.
- Additional safe-area insets describe application-added space. Do not add the
  system's current inset into that value again.
- Review scroll adjustment behavior before adding insets; do not double-apply the
  safe area to an already adjusted scroll region.

The safe-area guide is available on iOS 11+. Keep the project's existing verified
older-system layout path if needed. For manual layout, invalidate and recalculate
when safe-area changes require it; confirm callback availability in the SDK. Do
not read another view's still-unlaid-out frame inside a change notification.

## Keyboard decisions

On iOS 15+, consider `keyboardLayoutGuide` for layout relationships. Its default
behavior follows a docked keyboard; floating keyboard behavior requires a deliberate
policy and testing. A guide is not a replacement for unrelated notification work,
such as scrolling the active field into view or collecting analytics.

For older systems or a retained notification-based path, use the correct coordinate
space, the view's intersection with the keyboard, and fresh geometry. Preserve
animation and non-layout actions. Do not delete the old path until the replacement
covers the supported keyboard states and deployment versions.

## Verify

Exercise different left/right inset values, rotation, right-to-left direction,
sheets or child containers, and docked/floating/hardware keyboards where supported.
Check text and controls as well as backgrounds. The scanner cannot establish that
an offset is wrong or that runtime constraints are conflict-free.

Sources: [safeAreaLayoutGuide](https://developer.apple.com/documentation/uikit/uiview/safearealayoutguide),
[safe-area positioning](https://developer.apple.com/documentation/uikit/positioning-content-relative-to-the-safe-area),
[keyboard layout guide](https://developer.apple.com/documentation/uikit/adjusting-your-layout-with-keyboard-layout-guide).
