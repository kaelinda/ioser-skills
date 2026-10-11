import Foundation

/// Shared note for every iOS 27.1 demo.
///
/// The numeric cutoff is written at each call site as `#if compiler(>=6.4)`.
/// TODO: 6.4 is not confirmed by Apple documentation. The demo map suggested it
/// so a compiler older than that skips symbols that do not exist in the iOS 26
/// SDK. Replace 6.4 with the Swift compiler that ships in the Xcode containing
/// the iOS 27.1 SDK before treating the guard as authoritative.
enum DuoCompilerGuard {
    static let note = "TODO: #if compiler(>=6.4) is an unconfirmed threshold. It is not published on the iOS 27.1 symbol pages. canImport(UIKit) cannot tell those symbols apart from older UIKit."
}
