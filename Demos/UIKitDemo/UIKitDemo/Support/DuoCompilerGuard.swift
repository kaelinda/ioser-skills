import Foundation

/// Explicit opt-in. Xcode 27 and Xcode 27.1 both ship Swift 6.4:
/// compiler(>=6.4) is not a reliable iOS 27.1 SDK check.
enum DuoCompilerGuard {
    static let note = "Build the Debug-27.1 configuration with Xcode 27.1. The target xcconfig (Demos/Config/IOS27_1.xcconfig) appends IOS27_1_SDK to DEBUG. Do not use the compiler version to detect a specific SDK."
}
