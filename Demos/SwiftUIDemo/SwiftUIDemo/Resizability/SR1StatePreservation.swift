import SwiftUI

/// State belongs to the page, outside the layout choice. AnyLayout keeps the
/// same scroll view and editor identities when the available space changes.
struct SR1StatePreservation: View {
    private struct Session {
        var selectedID = 1
        var drafts: [Int: String] = [:]
        var topItemID: Int? = 1
    }

    private enum PreviewWidth: String, CaseIterable, Hashable {
        case full = "Full width"
        case narrow = "Narrow"
    }

    @State private var session = Session()
    @State private var previewWidth = PreviewWidth.full
    @FocusState private var editingDraft: Bool
    @ScaledMetric(relativeTo: .body) private var minimumWorkspaceHeight: CGFloat = 420
    private let itemIDs = Array(1...60)

    var body: some View {
        GeometryReader { geometry in
            let availableWidth = max(1, geometry.size.width - 32)
            let width = previewWidth == .narrow
                ? min(300, availableWidth * 0.72) : availableWidth
            let sideBySide = width >= 600
            let layout = sideBySide
                ? AnyLayout(HStackLayout(alignment: .top, spacing: 12))
                : AnyLayout(VStackLayout(alignment: .leading, spacing: 12))

            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    Text("uikit-app-resizability · State continuity")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                    Text("Select an item, edit its draft, then resize. Keep the selection, draft and place in the list.")
                    Text("Container preview only; it does not simulate a fold, reserved regions or system bars.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)

                    Picker("Preview width", selection: $previewWidth) {
                        ForEach(PreviewWidth.allCases, id: \.self) { mode in
                            Text(mode.rawValue).tag(mode)
                        }
                    }
                    .pickerStyle(.segmented)
                    .accessibilityIdentifier("resizability.preview")

                    Button("Jump to item 30") { session.topItemID = 30 }
                        .accessibilityIdentifier("resizability.jump")
                    Text("Container: \(Int(width)) pt · \(sideBySide ? "Side by side" : "Stacked")\nTop item: \(session.topItemID ?? 1)")
                        .font(.footnote)
                        .accessibilityIdentifier("resizability.position")

                    layout {
                        itemList
                            .frame(width: sideBySide ? (width - 36) * 0.44 : nil)
                            .frame(minHeight: 140, maxHeight: .infinity)
                        editor
                            .frame(maxWidth: .infinity, alignment: .topLeading)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    .padding(12)
                    .frame(width: width, height: max(minimumWorkspaceHeight, geometry.size.height - 220))
                    .background(Color(uiColor: .secondarySystemBackground), in: RoundedRectangle(cornerRadius: 12))
                    .frame(maxWidth: .infinity)
                }
                .padding(16)
            }
        }
        .navigationTitle("S-R1 Keep your place")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItemGroup(placement: .keyboard) {
                Spacer()
                Button("Done") { editingDraft = false }
            }
        }
    }

    private var itemList: some View {
        ScrollView {
            LazyVStack(spacing: 0) {
                ForEach(itemIDs, id: \.self) { id in
                    Button {
                        session.selectedID = id
                    } label: {
                        HStack {
                            Text("Item \(id)")
                            Spacer()
                            Image(systemName: "checkmark")
                                .opacity(session.selectedID == id ? 1 : 0)
                                .accessibilityHidden(true)
                        }
                        .padding(.horizontal, 12)
                        .padding(.vertical, 14)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityIdentifier("resizability.item.\(id)")
                    .accessibilityAddTraits(session.selectedID == id ? .isSelected : [])
                    .id(id)
                }
            }
            .scrollTargetLayout()
        }
        .scrollPosition(id: $session.topItemID, anchor: .top)
        .background(.background)
        .accessibilityIdentifier("resizability.items")
    }

    private var editor: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Selected item \(session.selectedID)")
                .font(.headline)
                .accessibilityIdentifier("resizability.selection")
            TextField("Write a draft", text: selectedDraft)
                .textFieldStyle(.roundedBorder)
                .focused($editingDraft)
                .submitLabel(.done)
                .onSubmit { editingDraft = false }
                .accessibilityLabel("Draft for selected item")
                .accessibilityIdentifier("resizability.draft")
            Text("Draft: \(session.drafts[session.selectedID, default: ""].count) characters")
                .font(.footnote)
            Text("Each item keeps its own draft while this page is open.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
    }

    private var selectedDraft: Binding<String> {
        Binding(
            get: { session.drafts[session.selectedID, default: ""] },
            set: { session.drafts[session.selectedID] = $0 }
        )
    }
}
