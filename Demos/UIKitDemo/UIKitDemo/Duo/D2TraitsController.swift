import UIKit

/// D2. Size class and display scale, plus interactive resizing when the OS has it.
final class D2TraitsController: StackPageController {
    private let readout = UILabel()

    init() { super.init(pageTitle: "D2 Size class") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 1",
            summary: "Lay out from horizontal and vertical size class. Register with registerForTraitChanges. Do not branch on a device name."
        )
        readout.numberOfLines = 0
        readout.font = .preferredFont(forTextStyle: .callout)
        stack.addArrangedSubview(readout)
        registerForTraitChanges([
            UITraitHorizontalSizeClass.self,
            UITraitVerticalSizeClass.self
        ]) { (self: Self, _: UITraitCollection) in
            self.refresh()
        }
        refresh()
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        refresh()
    }

    private func refresh() {
        var lines = [
            "horizontalSizeClass: \(name(traitCollection.horizontalSizeClass))",
            "verticalSizeClass: \(name(traitCollection.verticalSizeClass))",
            "displayScale: \(traitCollection.displayScale)",
            "bounds: \(Int(view.bounds.width))×\(Int(view.bounds.height))"
        ]
        if #available(iOS 26.0, *), let geometry = view.window?.windowScene?.effectiveGeometry {
            lines.append("isInteractivelyResizing: \(geometry.isInteractivelyResizing)")
        } else {
            lines.append("isInteractivelyResizing is on UIWindowScene.Geometry and needs iOS 26.")
        }
        readout.text = lines.joined(separator: "\n")
    }

    private func name(_ sizeClass: UIUserInterfaceSizeClass) -> String {
        switch sizeClass {
        case .compact: return "compact"
        case .regular: return "regular"
        default: return "unspecified"
        }
    }
}
