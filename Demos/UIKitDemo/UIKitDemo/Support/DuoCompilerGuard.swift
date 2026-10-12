import Foundation

/// Explicit opt-in. Xcode 27 and Xcode 27.1 both ship Swift 6.4:
/// compiler(>=6.4) is not a reliable iOS 27.1 SDK check.
enum DuoCompilerGuard {
    static let note = "Build with Xcode 27.1 and set OTHER_SWIFT_FLAGS=-DIOSER_DUO_SDK_27_1. Do not use the compiler version to detect a specific SDK."
}
