# Demo validation plan

CI checks exact Skill/mirror equality, metadata, SDK guards and compilation settings. The macOS job builds both Demo apps without Duo-only symbols, smoke-launches them on an available iPhone simulator, and compiles Duo-only paths **only if the runner has an iOS 27.1 SDK**. A skipped 27.1 path is not a pass for those symbols.

## Manual testing with Xcode 27.1 + Device Hub

- [ ] Build both projects with and without `Demos/Config/IOS27_1.xcconfig` (`SWIFT_ACTIVE_COMPILATION_CONDITIONS` includes `IOS27_1_SDK`); verify runtime and SDK-required placeholders give distinct messages.
- [ ] Use the iPhone Duo Simulator and Device Hub to test closed/outer screen, open/inner screen, partial fold, continuous resizing and orientation changes.
- [ ] Verify UIKit D3 and SwiftUI S-D2 read division/occlusion regions; no tappable content is covered by an active region.
- [ ] Verify UIKit D4/D5 and SwiftUI S-D3 split/overlay rearrange with available size.
- [ ] Verify UIKit D6 and SwiftUI S-D5 vertical-bar edge and compression/axis behaviors.
- [ ] Verify UIKit D8 and SwiftUI S-D4 report hinge availability and state without using hinge angle to select columns.
- [ ] Exercise Liquid Glass demos on iOS 26+, including Reduce Transparency, Reduce Motion, Increase Contrast, VoiceOver and Dynamic Type.
- [ ] Test both demos on pre-27.1 iOS runtimes to confirm older-OS fallbacks.
- [ ] Separately test a real UIKit camera capture accessory with an active capture session. D7 only demonstrates AVCaptureDevice.RotationCoordinator and explains UISceneAccessory; it does not register a working camera accessory.

CI does not currently automate physical fold/hinge transitions or camera accessory lifecycle. Native build and Device Hub testing require a macOS environment with appropriate Xcode and Simulator runtimes.
