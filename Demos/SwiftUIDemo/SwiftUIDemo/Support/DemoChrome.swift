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
    let page: String

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(page).font(.headline)
            Text("Requires Xcode 27.1")
                .font(.title3)
            Text(DuoCompilerGuardNote.text)
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

enum DuoCompilerGuardNote {
    /// TODO: 6.4 is not confirmed by Apple documentation. See the matching note in UIKitDemo.
    static let text = "TODO: #if compiler(>=6.4) is an unconfirmed threshold. It is not published on the iOS 27.1 symbol pages. canImport(SwiftUI) cannot tell those symbols apart from older SwiftUI."
}
