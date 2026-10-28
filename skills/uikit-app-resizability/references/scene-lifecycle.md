# Scene lifecycle and ownership

## Inspect actual wiring

Read the resolved scene manifest, static or dynamic scene configuration, delegate
class, target membership, storyboard root, and window construction. A class named
`SceneDelegate` or a manifest key alone does not establish adoption. Inspect
reconnection and existing mixed migration states instead of creating a second root.

For SwiftUI application lifecycle or framework-owned startup, review that host's
scene ownership first. Do not bolt a duplicate UIKit window onto it.

## Separate process work from scene work

| Existing responsibility | Migration direction |
| --- | --- |
| Database/service initialization and process-wide configuration | Keep once-per-process ownership. |
| Window and root UI construction | Connect them to the supplied `UIWindowScene`; preserve storyboard versus programmatic ownership. |
| UI activation, visibility, and per-window state | Review corresponding scene events as a coherent group. |
| Shared background work or resource management | Determine whether it depends on one scene or the aggregate state of all scenes before moving it. |
| URLs, user activities, restoration, and notifications | Trace cold launch and already-running routes. Preserve delivery exactly once. |

Do not copy a whole launch method into every scene. A callback with a similar
name can run at a different frequency or while another scene is still active.
Keep legitimate application-delegate methods. Review bodies and dependencies;
method-name matching is not a safe lifecycle migration.

## Change a coherent unit

If authorized, update configuration, target membership, scene delegate, window
ownership, and affected event routes together. Use `UIWindow(windowScene:)` on
iOS 13+ where programmatic ownership applies; retain a tested pre-iOS-13 app
lifecycle path if the project supports it. Avoid exposing one global window as
the answer for every caller; pass the scene/view context that owns the action.

The version-27 requirement for apps built with the latest SDK is **scene lifecycle
adoption**. Enabling multiple simultaneous scenes remains a separate product
decision. Preserve the current multiple-scenes setting unless changing that
capability is requested. A single-window app still needs correct scene routing.

## Verify

Build each affected target/configuration. Test cold launch, background/foreground,
disconnect/reconnect, restoration, URLs/user activities, and existing notification
flows. For enabled multi-scene apps, make one scene inactive while another remains
active and verify shared work and each scene's state. Include oldest-supported-OS
startup where applicable. Mark unavailable scenarios as not run with a reason.

Sources: [Transitioning to the UIKit scene-based life cycle](https://developer.apple.com/documentation/uikit/transitioning-to-the-uikit-scene-based-life-cycle),
[TN3187](https://developer.apple.com/documentation/technotes/tn3187-migrating-to-the-uikit-scene-based-life-cycle),
[UIWindow(windowScene:)](https://developer.apple.com/documentation/uikit/uiwindow/init(windowscene:)).
