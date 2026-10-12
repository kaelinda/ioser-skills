import SwiftUI

struct DemoPage<Content: View>: View {
    let title: String
    let skill: String
    let rule: String
    let summary: String
    @ViewBuilder var content: () -> Content

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text(skill)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                Text(rule)
                    .font(.headline)
                Text(summary)
                    .font(.subheadline)
                content()
            }
            .padding()
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .navigationTitle(title)
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct RequiresXcode271View: View {
    enum Reason { case sdk, runtime }
    let page: String
    var reason: Reason = .sdk

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(page).font(.headline)
            Text(reason == .sdk ? "Requires Xcode 27.1 SDK + opt-in" : "Requires iOS 27.1 runtime")
                .font(.title3)
            Text(reason == .sdk ? DuoCompilerGuardNote.text : "This build contains the APIs, but the device runs an older iOS version.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

enum DuoCompilerGuardNote {
    /// Only enable with Xcode 27.1 SDK.
    static let text = "With Xcode 27.1, set SWIFT_ACTIVE_COMPILATION_CONDITIONS to include IOS27_1_SDK via Demos/Config/IOS27_1.xcconfig. Swift 6.4 is shared by Xcode 27 and 27.1."
}
