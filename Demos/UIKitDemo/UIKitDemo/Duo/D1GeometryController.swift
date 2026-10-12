import UIKit

/// D1. `effectiveGeometry` is iOS 16. The delegate callback and `isInteractivelyResizing` are iOS 26.
final class D1GeometryController: StackPageController {
    private let readout = UILabel()

    init() { super.init(pageTitle: "D1 Scene geometry") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rules 2 and 10",
            summary: "Read UIWindowScene.effectiveGeometry (iOS 16), including Geometry.interfaceOrientation. UIWindowScene.interfaceOrientation is deprecated in iOS 26."
        )
        body("Apple’s page lists effectiveGeometry as introduced in iOS 16. UIWindowScene.interfaceOrientation has been deprecated since iOS 26; this page reads effectiveGeometry.interfaceOrientation instead. windowScene(_:didUpdateEffectiveGeometry:) and Geometry.isInteractivelyResizing are iOS 26.")
        readout.numberOfLines = 0
        readout.font = .preferredFont(forTextStyle: .callout)
        stack.addArrangedSubview(readout)
        NotificationCenter.default.addObserver(
            self,
            selector: #selector(refresh),
            name: .demoEffectiveGeometryDidUpdate,
            object: nil
        )
    }

    deinit {
        NotificationCenter.default.removeObserver(self)
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        refresh()
    }

    @objc private func refresh() {
        guard let scene = view.window?.windowScene else {
            readout.text = "Window scene is not available yet."
            return
        }
        let geometry = scene.effectiveGeometry
        var lines = [
            "View bounds: \(Int(view.bounds.width))×\(Int(view.bounds.height))",
            "effectiveGeometry.interfaceOrientation: \(orientationName(geometry.interfaceOrientation))",
            "Scene screen scale via traits: \(traitCollection.displayScale)"
        ]
        if #available(iOS 26.0, *) {
            lines.append("isInteractivelyResizing: \(geometry.isInteractivelyResizing)")
        } else {
            lines.append("isInteractivelyResizing needs iOS 26.")
        }
        lines.append("UIScreen.main is not read. Geometry.systemFrame is documented for Mac Catalyst, so it is not read on iOS.")
        readout.text = lines.joined(separator: "\n")
    }

    private func orientationName(_ orientation: UIInterfaceOrientation) -> String {
        switch orientation {
        case .portrait: return "portrait"
        case .portraitUpsideDown: return "portraitUpsideDown"
        case .landscapeLeft: return "landscapeLeft"
        case .landscapeRight: return "landscapeRight"
        default: return "unknown"
        }
    }
}
