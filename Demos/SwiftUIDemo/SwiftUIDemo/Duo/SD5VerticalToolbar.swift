import SwiftUI

/// S-D5. `toolbarVerticalBehavior`, `ToolbarContent.axisBehavior`, and `toolbarVerticalEdge` are iOS 27.1 beta.
struct SD5VerticalToolbar: View {
    var body: some View {
        DemoPage(
            title: "S-D5 Vertical toolbar",
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rules 5, 6, and 7",
            summary: "toolbarVerticalBehavior(.automatic) matches preferredVerticalBarBehavior. axisBehavior on a toolbar item matches UIBarButtonItem.axisBehavior. toolbarVerticalEdge is the preferred edge."
        ) {
            // Explicit SDK opt-in; see DuoCompilerGuardNote.
            #if IOSER_DUO_SDK_27_1
            if #available(iOS 27.1, *) {
                VerticalToolbarSample()
            } else {
                RequiresXcode271View(page: "S-D5 Vertical toolbar", reason: .runtime)
            }
            #else
            RequiresXcode271View(page: "S-D5 Vertical toolbar", reason: .sdk)
            #endif
        }
    }
}

#if IOSER_DUO_SDK_27_1
@available(iOS 27.1, *)
private struct VerticalToolbarSample: View {
    @Environment(\.toolbarVerticalEdge) private var edge

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(DuoCompilerGuardNote.text)
                .font(.footnote)
                .foregroundStyle(.secondary)
            Text("toolbarVerticalEdge: \(edgeName)")
            Text(".disabled exists for a stable horizontal chrome, such as playback. This screen stays on .automatic and does not flip the behavior as content changes.")
                .font(.footnote)
        }
        .toolbarVerticalBehavior(.automatic)
        .toolbar {
            ToolbarItem(placement: .primaryAction) {
                Button("Pin") {}
            }
            .axisBehavior(.verticalPreferred)
            ToolbarItem(placement: .confirmationAction) {
                Button("Done") {}
            }
            .axisBehavior(.horizontalOnly)
        }
    }

    private var edgeName: String {
        switch edge {
        case .leading: return "leading"
        case .trailing: return "trailing"
        case nil: return "none"
        }
    }
}
#endif
