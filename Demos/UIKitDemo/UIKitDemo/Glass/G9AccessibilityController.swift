import UIKit

/// G9. Reduce Transparency, Reduce Motion, and Increase Contrast, plus the pre-iOS 26 blur fallback.
final class G9AccessibilityController: StackPageController {
    private let status = UILabel()
    private let host = UIView()
    private var surface: UIView?

    init() { super.init(pageTitle: "G9 Accessibility") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rules 9 and 10",
            summary: "Gate UIGlassEffect with #available. Replace custom glass when Reduce Transparency is on. Do not add motion when Reduce Motion is on. Read Increase Contrast from isDarkerSystemColorsEnabled and accessibilityContrast."
        )
        status.numberOfLines = 0
        status.font = .preferredFont(forTextStyle: .callout)
        stack.addArrangedSubview(status)

        host.translatesAutoresizingMaskIntoConstraints = false
        host.heightAnchor.constraint(equalToConstant: 100).isActive = true
        stack.addArrangedSubview(host)

        let center = NotificationCenter.default
        center.addObserver(self, selector: #selector(refresh), name: UIAccessibility.reduceTransparencyStatusDidChangeNotification, object: nil)
        center.addObserver(self, selector: #selector(refresh), name: UIAccessibility.reduceMotionStatusDidChangeNotification, object: nil)
        center.addObserver(self, selector: #selector(refresh), name: UIAccessibility.darkerSystemColorsStatusDidChangeNotification, object: nil)
        registerForTraitChanges([UITraitAccessibilityContrast.self]) { (self: Self, _: UITraitCollection) in
            self.refresh()
        }
        refresh()
    }

    deinit {
        NotificationCenter.default.removeObserver(self)
    }

    @objc private func refresh() {
        let contrast = traitCollection.accessibilityContrast == .high ? "high" : "normal"
        status.text = [
            "Reduce Transparency: \(UIAccessibility.isReduceTransparencyEnabled)",
            "Reduce Motion: \(UIAccessibility.isReduceMotionEnabled)",
            "Increase Contrast (isDarkerSystemColorsEnabled): \(UIAccessibility.isDarkerSystemColorsEnabled)",
            "traitCollection.accessibilityContrast: \(contrast)"
        ].joined(separator: "\n")

        surface?.removeFromSuperview()
        let next = makeSurface()
        next.translatesAutoresizingMaskIntoConstraints = false
        host.addSubview(next)
        NSLayoutConstraint.activate([
            next.leadingAnchor.constraint(equalTo: host.leadingAnchor),
            next.trailingAnchor.constraint(equalTo: host.trailingAnchor),
            next.topAnchor.constraint(equalTo: host.topAnchor),
            next.bottomAnchor.constraint(equalTo: host.bottomAnchor)
        ])
        surface = next
    }

    private func makeSurface() -> UIView {
        let label = UILabel()
        label.text = "Surface"
        label.translatesAutoresizingMaskIntoConstraints = false
        if UIAccessibility.isDarkerSystemColorsEnabled {
            label.textColor = .label
        }

        if UIAccessibility.isReduceTransparencyEnabled {
            let solid = UIView()
            solid.backgroundColor = .secondarySystemBackground
            solid.addSubview(label)
            NSLayoutConstraint.activate([
                label.centerXAnchor.constraint(equalTo: solid.centerXAnchor),
                label.centerYAnchor.constraint(equalTo: solid.centerYAnchor)
            ])
            return solid
        }

        let effectView: UIVisualEffectView
        if #available(iOS 26.0, *) {
            effectView = UIVisualEffectView(effect: UIGlassEffect(style: .regular))
        } else {
            effectView = UIVisualEffectView(effect: UIBlurEffect(style: .systemChromeMaterial))
        }
        effectView.contentView.addSubview(label)
        NSLayoutConstraint.activate([
            label.centerXAnchor.constraint(equalTo: effectView.contentView.centerXAnchor),
            label.centerYAnchor.constraint(equalTo: effectView.contentView.centerYAnchor)
        ])
        return effectView
    }
}
