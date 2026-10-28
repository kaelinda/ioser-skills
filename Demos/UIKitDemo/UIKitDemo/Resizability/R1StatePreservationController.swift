import UIKit

/// Page-local state survives geometry changes because the views and model stay alive.
/// This is a container-resizing exercise, not a simulation of folding hardware.
final class R1StatePreservationController: UIViewController, UITableViewDataSource, UITableViewDelegate, UITextFieldDelegate {
    private struct ScrollAnchor {
        var itemID = 1
        var fractionWithinRow: CGFloat = 0
    }

    private struct Session {
        var selectedID = 1
        var drafts: [Int: String] = [:]
        var scrollAnchor = ScrollAnchor()
    }

    private let itemIDs = Array(1...60)
    private var session = Session()
    private let pageScroll = UIScrollView()
    private let content = UIStackView()
    private let preview = UISegmentedControl(items: ["Full width", "Narrow"])
    private let status = UILabel()
    private let workspaceHost = UIView()
    private let workspace = UIStackView()
    private let table = UITableView(frame: .zero, style: .plain)
    private let editor = UIStackView()
    private let selectionLabel = UILabel()
    private let draftField = UITextField()
    private let draftStatus = UILabel()
    private var workspaceWidth: NSLayoutConstraint!
    private var workspaceHeight: NSLayoutConstraint!
    private var splitTableWidth: NSLayoutConstraint!
    private var splitTableHeight: NSLayoutConstraint!
    private var lastTableSize = CGSize.zero
    private var applyingLayout = false

    init() {
        super.init(nibName: nil, bundle: nil)
        title = "R1 Keep your place"
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) is not used")
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .systemBackground
        navigationItem.largeTitleDisplayMode = .never

        pageScroll.translatesAutoresizingMaskIntoConstraints = false
        content.translatesAutoresizingMaskIntoConstraints = false
        content.axis = .vertical
        content.spacing = 12
        view.addSubview(pageScroll)
        pageScroll.addSubview(content)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            pageScroll.topAnchor.constraint(equalTo: safe.topAnchor),
            pageScroll.leadingAnchor.constraint(equalTo: safe.leadingAnchor),
            pageScroll.trailingAnchor.constraint(equalTo: safe.trailingAnchor),
            pageScroll.bottomAnchor.constraint(equalTo: view.keyboardLayoutGuide.topAnchor),
            content.topAnchor.constraint(equalTo: pageScroll.contentLayoutGuide.topAnchor, constant: 16),
            content.leadingAnchor.constraint(equalTo: pageScroll.contentLayoutGuide.leadingAnchor, constant: 16),
            content.trailingAnchor.constraint(equalTo: pageScroll.contentLayoutGuide.trailingAnchor, constant: -16),
            content.bottomAnchor.constraint(equalTo: pageScroll.contentLayoutGuide.bottomAnchor, constant: -16),
            content.widthAnchor.constraint(equalTo: pageScroll.frameLayoutGuide.widthAnchor, constant: -32)
        ])

        content.addArrangedSubview(label("uikit-app-resizability · State continuity", style: .footnote))
        content.addArrangedSubview(label("Select an item, edit its draft, then resize. Keep the selection, draft and place in the list.", style: .body))
        content.addArrangedSubview(label("Container preview only; it does not simulate a fold, reserved regions or system bars.", style: .footnote))

        preview.selectedSegmentIndex = 0
        preview.accessibilityIdentifier = "resizability.preview"
        preview.addTarget(self, action: #selector(previewChanged), for: .valueChanged)
        content.addArrangedSubview(preview)

        let jump = UIButton(type: .system)
        jump.setTitle("Jump to item 30", for: .normal)
        jump.accessibilityIdentifier = "resizability.jump"
        jump.addTarget(self, action: #selector(jumpToMiddle), for: .touchUpInside)
        content.addArrangedSubview(jump)
        status.numberOfLines = 0
        status.font = .preferredFont(forTextStyle: .footnote)
        status.adjustsFontForContentSizeCategory = true
        status.accessibilityIdentifier = "resizability.position"
        content.addArrangedSubview(status)

        content.addArrangedSubview(workspaceHost)
        workspace.translatesAutoresizingMaskIntoConstraints = false
        workspace.axis = .vertical
        workspace.spacing = 12
        workspace.isLayoutMarginsRelativeArrangement = true
        workspace.directionalLayoutMargins = NSDirectionalEdgeInsets(top: 12, leading: 12, bottom: 12, trailing: 12)
        workspace.backgroundColor = .secondarySystemBackground
        workspace.layer.cornerRadius = 12
        workspaceHost.addSubview(workspace)
        workspaceWidth = workspace.widthAnchor.constraint(equalToConstant: 280)
        workspaceWidth.priority = UILayoutPriority(999)
        workspaceHeight = workspaceHost.heightAnchor.constraint(equalToConstant: 420)
        NSLayoutConstraint.activate([
            workspace.centerXAnchor.constraint(equalTo: workspaceHost.centerXAnchor),
            workspace.topAnchor.constraint(equalTo: workspaceHost.topAnchor),
            workspace.bottomAnchor.constraint(equalTo: workspaceHost.bottomAnchor),
            workspace.widthAnchor.constraint(lessThanOrEqualTo: workspaceHost.widthAnchor),
            workspaceWidth,
            workspaceHeight
        ])

        table.dataSource = self
        table.delegate = self
        // Each row has one short title. Scale its height with Dynamic Type and
        // avoid estimated heights so a saved middle-row anchor is deterministic.
        table.rowHeight = 52
        table.estimatedRowHeight = 0
        table.contentInsetAdjustmentBehavior = .never
        table.accessibilityIdentifier = "resizability.items"
        table.register(UITableViewCell.self, forCellReuseIdentifier: "item")
        table.heightAnchor.constraint(greaterThanOrEqualToConstant: 140).isActive = true
        workspace.addArrangedSubview(table)

        editor.axis = .vertical
        editor.spacing = 10
        editor.setContentHuggingPriority(.required, for: .vertical)
        editor.setContentCompressionResistancePriority(.required, for: .vertical)
        selectionLabel.numberOfLines = 0
        selectionLabel.font = .preferredFont(forTextStyle: .headline)
        selectionLabel.adjustsFontForContentSizeCategory = true
        selectionLabel.accessibilityIdentifier = "resizability.selection"
        editor.addArrangedSubview(selectionLabel)

        draftField.borderStyle = .roundedRect
        draftField.placeholder = "Write a draft"
        draftField.font = .preferredFont(forTextStyle: .body)
        draftField.adjustsFontForContentSizeCategory = true
        draftField.accessibilityLabel = "Draft for selected item"
        draftField.accessibilityIdentifier = "resizability.draft"
        draftField.returnKeyType = .done
        draftField.delegate = self
        draftField.addTarget(self, action: #selector(draftChanged), for: .editingChanged)
        editor.addArrangedSubview(draftField)
        draftStatus.numberOfLines = 0
        draftStatus.font = .preferredFont(forTextStyle: .footnote)
        draftStatus.adjustsFontForContentSizeCategory = true
        editor.addArrangedSubview(draftStatus)
        editor.addArrangedSubview(label("Each item keeps its own draft while this page is open.", style: .footnote))
        workspace.addArrangedSubview(editor)
        splitTableWidth = table.widthAnchor.constraint(equalTo: workspace.widthAnchor, multiplier: 0.44)
        splitTableHeight = table.heightAnchor.constraint(equalTo: workspace.heightAnchor, constant: -24)
        updateEditor()
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        guard !applyingLayout, workspaceHost.bounds.width > 0 else { return }
        applyingLayout = true
        defer { applyingLayout = false }

        let availableWidth = workspaceHost.bounds.width
        // These are content breakpoints, never an assumption about device/screen size.
        let targetWidth = preview.selectedSegmentIndex == 1
            ? min(300, availableWidth * 0.72) : availableWidth
        let sideBySide = targetWidth >= 600
        let targetHeight = max(
            UIFontMetrics(forTextStyle: .body).scaledValue(for: 420),
            pageScroll.bounds.height - 220
        )
        if workspaceWidth.constant != targetWidth { workspaceWidth.constant = targetWidth }
        if workspaceHeight.constant != targetHeight { workspaceHeight.constant = targetHeight }
        let rowHeight = ceil(UIFontMetrics(forTextStyle: .body).scaledValue(for: 52))
        let rowHeightChanged = table.rowHeight != rowHeight
        if rowHeightChanged { table.rowHeight = rowHeight }
        let targetAxis: NSLayoutConstraint.Axis = sideBySide ? .horizontal : .vertical
        if workspace.axis != targetAxis {
            splitTableWidth.isActive = false
            splitTableHeight.isActive = false
            workspace.axis = targetAxis
            workspace.alignment = sideBySide ? .top : .fill
            splitTableWidth.isActive = sideBySide
            splitTableHeight.isActive = sideBySide
        }
        view.layoutIfNeeded()

        if table.bounds.size != lastTableSize || rowHeightChanged {
            restoreListAnchor()
            lastTableSize = table.bounds.size
        }
        updateStatus()
        if draftField.isFirstResponder {
            let fieldRect = draftField.convert(draftField.bounds, to: pageScroll)
            pageScroll.scrollRectToVisible(fieldRect.insetBy(dx: 0, dy: -12), animated: false)
        }
    }

    @objc private func previewChanged() {
        view.setNeedsLayout()
        view.layoutIfNeeded()
    }

    @objc private func jumpToMiddle() {
        session.scrollAnchor = ScrollAnchor(itemID: 30, fractionWithinRow: 0)
        restoreListAnchor()
        updateStatus()
    }

    @objc private func draftChanged() {
        session.drafts[session.selectedID] = draftField.text ?? ""
        draftStatus.text = "Draft: \(draftField.text?.count ?? 0) characters"
    }

    private func updateEditor() {
        selectionLabel.text = "Selected item \(session.selectedID)"
        draftField.text = session.drafts[session.selectedID, default: ""]
        draftStatus.text = "Draft: \(draftField.text?.count ?? 0) characters"
    }

    private func updateStatus() {
        let layout = workspace.axis == .horizontal ? "Side by side" : "Stacked"
        status.text = "Container: \(Int(workspace.bounds.width)) pt · \(layout)\nTop item: \(session.scrollAnchor.itemID)"
    }

    private func recordListAnchor() {
        guard let first = table.indexPathsForVisibleRows?.min() else { return }
        let rowRect = table.rectForRow(at: first)
        let offset = table.contentOffset.y + table.adjustedContentInset.top - rowRect.minY
        session.scrollAnchor = ScrollAnchor(
            itemID: itemIDs[first.row],
            fractionWithinRow: min(1, max(0, offset / max(1, rowRect.height)))
        )
        updateStatus()
    }

    private func restoreListAnchor() {
        guard let row = itemIDs.firstIndex(of: session.scrollAnchor.itemID) else { return }
        table.layoutIfNeeded()
        let rowRect = table.rectForRow(at: IndexPath(row: row, section: 0))
        let minimumY = -table.adjustedContentInset.top
        let maximumY = max(minimumY, table.contentSize.height - table.bounds.height + table.adjustedContentInset.bottom)
        let targetY = rowRect.minY + session.scrollAnchor.fractionWithinRow * rowRect.height - table.adjustedContentInset.top
        table.setContentOffset(CGPoint(x: 0, y: min(maximumY, max(minimumY, targetY))), animated: false)
    }

    func tableView(_ tableView: UITableView, numberOfRowsInSection section: Int) -> Int { itemIDs.count }

    func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {
        let cell = tableView.dequeueReusableCell(withIdentifier: "item", for: indexPath)
        let id = itemIDs[indexPath.row]
        var configuration = cell.defaultContentConfiguration()
        configuration.text = "Item \(id)"
        configuration.textProperties.font = .preferredFont(forTextStyle: .body)
        cell.contentConfiguration = configuration
        cell.accessoryType = id == session.selectedID ? .checkmark : .none
        if id == session.selectedID {
            cell.accessibilityTraits.insert(.selected)
        } else {
            cell.accessibilityTraits.remove(.selected)
        }
        cell.accessibilityIdentifier = "resizability.item.\(id)"
        return cell
    }

    func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        let previous = session.selectedID
        session.selectedID = itemIDs[indexPath.row]
        let changedRows = Set([previous, session.selectedID]).compactMap { id in
            itemIDs.firstIndex(of: id).map { IndexPath(row: $0, section: 0) }
        }
        table.reconfigureRows(at: changedRows)
        updateEditor()
    }

    func scrollViewDidScroll(_ scrollView: UIScrollView) {
        // Geometry-driven offset changes must not overwrite the saved user position.
        guard scrollView === table, !applyingLayout,
              table.isDragging || table.isDecelerating || table.isTracking else { return }
        recordListAnchor()
    }

    func scrollViewDidEndDecelerating(_ scrollView: UIScrollView) {
        if scrollView === table { recordListAnchor() }
    }

    func scrollViewDidEndDragging(_ scrollView: UIScrollView, willDecelerate decelerate: Bool) {
        if scrollView === table, !decelerate { recordListAnchor() }
    }

    func textFieldShouldReturn(_ textField: UITextField) -> Bool {
        textField.resignFirstResponder()
        return true
    }

    private func label(_ text: String, style: UIFont.TextStyle) -> UILabel {
        let result = UILabel()
        result.text = text
        result.font = .preferredFont(forTextStyle: style)
        result.adjustsFontForContentSizeCategory = true
        result.numberOfLines = 0
        if style == .footnote { result.textColor = .secondaryLabel }
        return result
    }
}
