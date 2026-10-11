import UIKit

/// Shown when the iOS 27.1 SDK symbols are not compiled in, or the OS is older.
final class RequiresXcode271Controller: StackPageController {
    init(page: String) {
        super.init(pageTitle: page)
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        heading("Requires Xcode 27.1")
        body(DuoCompilerGuard.note)
        body("This placeholder is the page you get when the compiler guard excludes the iOS 27.1 symbols, or when the running system is older than iOS 27.1.")
    }
}
