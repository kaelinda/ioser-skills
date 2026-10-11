import UIKit

/// G1. Documented initializer is `init(style:)`, not a parameterless `UIGlassEffect()`.
final class G1BasicGlassController: StackPageController {
    init() { super.init(pageTitle: "G1 Basic glass") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rules 2 and 3",
            summary: "Host UIGlassEffect in a UIVisualEffectView. Put foreground views in contentView, and keep alpha at 1."
        )
        body("The symbol page documents init(style:). This page does not call a parameterless UIGlassEffect().")

        let host = UIView()
        host.translatesAutoresizingMaskIntoConstraints = false
        host.heightAnchor.constraint(equalToConstant: 140).isActive = true
        stack.addArrangedSubview(host)

        let panel = makePanel()
        panel.translatesAutoresizingMaskIntoConstraints = false
        host.addSubview(panel)
        NSLayoutConstraint.activate([
            panel.leadingAnchor.constraint(equalTo: host.leadingAnchor),
            panel.trailingAnchor.constraint(equalTo: host.trailingAnchor),
            panel.topAnchor.constraint(equalTo: host.topAnchor),
            panel.bottomAnchor.constraint(equalTo: host.bottomAnchor)
        ])
    }

    private func makePanel() -> UIView {
        let title = UILabel()
        title.text = "Glass panel"
        title.translatesAutoresizingMaskIntoConstraints = false

        if #available(iOS 26.0, *) {
            let effect = UIGlassEffect(style: .regular)
            let panel = UIVisualEffectView(effect: effect)
            panel.contentView.addSubview(title)
            NSLayoutConstraint.activate([
                title.centerXAnchor.constraint(equalTo: panel.contentView.centerXAnchor),
                title.centerYAnchor.constraint(equalTo: panel.contentView.centerYAnchor)
            ])
            return panel
        }

        let fallback = UIVisualEffectView(effect: UIBlurEffect(style: .systemChromeMaterial))
        fallback.contentView.addSubview(title)
        NSLayoutConstraint.activate([
            title.centerXAnchor.constraint(equalTo: fallback.contentView.centerXAnchor),
            title.centerYAnchor.constraint(equalTo: fallback.contentView.centerYAnchor)
        ])
        return fallback
    }
}
