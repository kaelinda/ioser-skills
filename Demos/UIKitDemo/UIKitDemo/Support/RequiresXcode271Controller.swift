import UIKit

/// Distinguishes missing SDK/compile opt-in from an older running OS.
final class RequiresXcode271Controller: StackPageController {
    enum Reason { case sdk, runtime }
    private let reason: Reason

    init(page: String, reason: Reason = .sdk) {
        self.reason = reason
        super.init(pageTitle: page)
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        if reason == .sdk {
            heading("Requires Xcode 27.1 SDK + opt-in")
            body(DuoCompilerGuard.note)
        } else {
            heading("Requires iOS 27.1 runtime")
            body("The SDK symbols were compiled, but this device runs an older iOS version.")
        }
    }
}
