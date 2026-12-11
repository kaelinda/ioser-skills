# UIKit iPhone Duo Migration & Rollout Workflow

Practical workflow for bringing an existing UIKit app from compatibility mode to a shippable iPhone Duo experience. All API signatures remain governed by [reference.md](../reference.md) and Apple's official documentation. Code snippets below are structural templates; compile and verify them against your target SDK and scheme in Xcode.

## 1. Build SDK vs. Minimum Deployment Target

Upgrading the build SDK changes runtime behavior and unlocks new symbols; it does **not** require raising the app's Minimum Deployment Target.

| Linked SDK | Documented Duo Runtime Behavior | Engineering Action |
| --- | --- | --- |
| iOS 26 or earlier | App runs centered in compatibility layout on the inner display; outer display avoids status bar and camera cutouts | Capture baseline screenshots and core journeys before upgrading the SDK; do not treat compatibility layout as adapted |
| iOS 27 | App resizes dynamically across most of the inner display while still avoiding one-sided status bar space | Surface width, orientation, bar, and cached-geometry issues early |
| iOS 27.1 or later | Full display area available; system navigation, toolbar, and tab bars can adopt vertical placement in applicable poses | Build with Xcode 27.1+ as the adaptation baseline; verify asymmetric safe areas, vertical bars, and reachability |

- Guard iOS 27.1 symbols at **compile time** with a custom build flag (e.g. `#if IOS27_1_SDK`) and at **runtime** with `if #available(iOS 27.1, *)` / `@available(iOS 27.1, *)`. Remember Xcode 27 and Xcode 27.1 both ship Swift 6.4, so `#if compiler(>=6.4)` is not an SDK guard.
- For Mac Catalyst targets, check iOS 27.1-only symbols against the Xcode 27.1 release notes and wrap with `#if !targetEnvironment(macCatalyst)` where required.
- Confirm adoption of the [UIKit scene-based life cycle](https://developer.apple.com/documentation/uikit/transitioning-to-the-uikit-scene-based-life-cycle). Apps linked against the iOS 27 SDK must adopt scenes to launch. Create programmatic windows with `UIWindow(windowScene:)`; do not construct an extra window in Storyboard-driven apps.
- Do not treat `UIRequiresFullScreen` or orientation locking as a workaround; folding and unfolding still resize the window.

## 2. Audit Three Highest-Risk User Journeys First

Before writing code, pick and baseline:
1. **Home -> List -> Detail** (navigation and column collapse/expand)
2. **Compose / Edit -> Save** (keyboard, focus, draft persistence, duplicate-submission prevention)
3. **Most complex screen** (media player, camera, canvas, or custom overlays)

For each journey, record owning container, system/custom bars, active async tasks, critical buttons, state owner, and existing regression tests. Fix launch blockers, unreachable primary actions, lost drafts, and duplicate writes before visual polish.

Use `uikit-app-resizability` (or Apple's App Resizability skill via `xcrun agent skills export`) for the initial static inventory, then manually inspect hardcoded column counts/point dimensions, one-shot layout in `viewDidLoad`/`viewIsAppearing`, fixed bar-height padding, third-party sheets/keyboards, and custom transitions.

### Choosing a Migration Strategy

| Strategy & Evidence | Best Starting Point | Trade-offs | Evidence Boundary |
| --- | --- | --- | --- |
| **Apple default: standard bars & containers** ([Prepare](https://developer.apple.com/iphone-duo/prepare/) · [Raise the bar](https://developer.apple.com/videos/play/tech-talks/111462/)) | Apps using system navigation or migrating fragmented custom bars | System handles pose transitions, asymmetric safe areas, sheets, and bar placement; still verify item ordering, state restoration, and fallbacks | Platform guidance, not validation of your app |
| **Selective custom-bar retention** (e.g. per-controller `preferredVerticalBarBehavior = .disabled` + `UIView.LayoutRegion.bar(onEdge:extent:)`) | Apps already adaptive for iPad/Catalyst with mature custom bars where a single back button would waste a vertical bar | Smaller initial diff, but your code owns collision avoidance, RTL, accessibility, and pose regressions | Case-specific trade-off; not a global default for UIKit apps |
| **Task-driven inner-screen enhancement** (e.g. side-by-side media + transcript or map + reviews) | Screens where side-by-side reference genuinely eliminates back-and-forth switching | Higher task efficiency on unfolded inner screen; must keep secondary content reachable in compact poses and preserve playback/edit continuity | Product pattern; does not dictate a specific framework or API |

**Recommended order:** default to Apple's standard bars and containers; opt out per screen only when a mature custom bar demonstrably regresses; add inner-screen split/overlay enhancements only where side-by-side view improves the user's task.

## 3. Phased Implementation

### Phase 1: Geometry Source, Local Layout, and State Ownership

1. **Per-scene state isolation.** Keep selection IDs, navigation routes, and active form/draft state scoped to each `UISceneSession` (or a scene-owned coordinator). Share database/network services across scenes, never a single global route. Persist drafts that must survive process termination; evaluate `stateRestorationActivity(for:)` for restorable navigation instead of reloading from disk on every resize.
2. **Local space only.** Use `safeAreaLayoutGuide` and `layoutMarginsGuide` with leading/trailing constraints. Let decorative backgrounds bleed edge-to-edge while keeping interactive controls inside safe areas. For manual layout, use `bounds.inset(by: safeAreaInsets)` with independent edges (never mirror one edge as `left * 2`). Anchor scroll positions by stable business ID rather than raw pixel offset.
3. **Content-driven breakpoints.** Derive column counts from minimum readable column width, spacing, container width, and Dynamic Type (fall back to single column at accessibility text sizes). In `UICollectionViewCompositionalLayout`, read `environment.container.effectiveContentSize` without subtracting the same insets twice.
4. **Re-entrant layout updates.** Gate expensive image/grid recalculations on actual input changes. Update geometry in `layoutSubviews` / `viewDidLayoutSubviews` and coordinate animations via `viewWillTransition(to:with:)` when invoked—without assuming `viewWillTransition` fires for every resize. Never rebuild child controllers, re-register observers, re-fire network writes, or reset forms during layout passes.
5. **Media framing.** Re-check `.scaleAspectFill` across wide, narrow, and half-folded aspect ratios so subjects and captions are not cropped unexpectedly.

### Phase 2: System Navigation, Vertical Bars, and Mixed Stacks

- **List-to-detail continuity.** Prefer column-style `UISplitViewController(style: .doubleColumn)` (iOS 14+). Provide `.primary`, `.secondary`, and (when default collapse cannot restore the route) `.compact` backed by a shared scene coordinator holding `selectedID` and draft state. Never insert the same child controller instance into two parent containers simultaneously. Verify: *Detail -> Edit -> Fold to outer screen -> Back -> Unfold* preserves the same item and unsaved draft.
- **Vertical bars.** Prefer `UINavigationController`-managed `toolbarItems`, `UINavigationItem`, and `UITabBarController`. Keep `preferredVerticalBarBehavior` at `.automatic` unless an entire screen genuinely requires horizontal bars; forward `childForPreferredVerticalBarBehavior` in custom containers. Use `UIBarButtonItem.axisBehavior` (`.verticalPreferred` / `.horizontalOnly`), `UINavigationItem.verticalBarCompressionBehavior`, `visibilityPriority`, `pinnedTrailingGroup`, and overflow ordering so Save/Close/Back remain reachable in compact heights.
- **Mixed UIKit + SwiftUI (`UIHostingController`).** Assign a single owner for navigation chrome, keyboard insets, modal presentations, and routing. Do not nest a second navigation stack inside a hosted SwiftUI root when UIKit already owns navigation. Delegate SwiftUI-owned views to `swiftui-iphone-duo`.

### Phase 3: Optional Duo Enhancements (Only When Task Value Is Clear)

- **Related content pairs (`UIArrangementViewController`, iOS 27.1+).** Use `.split` when both panes should remain visible (e.g. video + transcript) and `.overlay` when a secondary layer floats over primary content and separates on fold. Restrict axes with `.axes(.horizontal)` when needed, and always provide an alternate entry point (toolbar/sheet) when only `.primary` is shown. Do not place `UIArrangementViewController` inside a scroll/collection view or wrap `UISplitViewController` / `UITabBarController` inside it. Keep playback/editor services outside the arrangement so panes share state without restarting sessions.
- **Custom avoidance (`UIView.ReservedRegion`, iOS 27.1+).** Query `.division` (fold) and `.occlusion` (camera/cutout) separately from the view laying out the controls. `frame` is already in that view's coordinate space and includes system margins—do not add `margins` twice. Use `.includeInactive` only to avoid layout jumps, checking `isActive` before treating a region as a hard blocker. When updating Auto Layout constants from reserved regions, read them inside `updateConstraints()` without calling `setNeedsUpdateConstraints()` recursively or recreating constraints every pass.
- **Optional hinge, multi-window, and scene accessories.** Use `UIHingeInteraction` only for physical interaction effects (reset when `update.hinge` is `nil`). Support system Split View resizing even in single-window apps; if multi-window is enabled, handle scene-creation unavailability on the outer display via `UIWindowSceneActivationAction`. Treat `UISceneAccessory.cameraCapture(sceneConfiguration:)` as capability-gated and hardware-verified.

## 4. Phased Rollout

- **PR 1 (Baseline):** Confirm scene lifecycle, remove global screen/orientation layout assumptions, preserve standard navigation. Record baseline flows on both standard iPhone and Duo.
- **PR 2 (Navigation, Bars, State):** Migrate key journey bars, compact/expanded routing, keyboard avoidance (`keyboardLayoutGuide`), and state-continuity regression tests.
- **PR 3 (Optional Enhancement):** Add `UIArrangementViewController` or `UIView.ReservedRegion` to high-value screens behind an app-level feature flag for fallback (note that SDK-driven system bar/layout changes are controlled by the linked SDK, not an app flag).
- **Pre-release:** Run the scenarios in [acceptance-matrix.md](acceptance-matrix.md) and record actual build, Simulator, and hardware evidence separately. Never claim device verification or App Store readiness without recorded runs.

## References

- [API details & verified signatures](../reference.md)
- [Pre-release acceptance matrix & verification template](acceptance-matrix.md)
- [Apple: Prepare your app for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/)
- [Apple: Designing for iPhone Duo (HIG)](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo)
- [Apple Tech Talks: Prepare (111461)](https://developer.apple.com/videos/play/tech-talks/111461/) · [Raise the bar (111462)](https://developer.apple.com/videos/play/tech-talks/111462/) · [Adaptive layouts (111463)](https://developer.apple.com/videos/play/tech-talks/111463/) · [Displays and scenes (111464)](https://developer.apple.com/videos/play/tech-talks/111464/)
