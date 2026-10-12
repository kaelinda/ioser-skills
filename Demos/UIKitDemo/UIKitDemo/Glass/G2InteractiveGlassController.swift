import UIKit

/// G2. `isInteractive`, `tintColor`, and `Style.regular` / `.clear` are on the iOS 26 symbol pages.
final class G2InteractiveGlassController: StackPageController {
    private let host = UIView()
    private var panel: UIVisualEffectView?
    private let interactiveSwitch = UISwitch()
    private let clearSwitch = UISwitch()
    private let tintSwitch = UISwitch()

    init() { super.init(pageTitle: "G2 Interactive glass") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 2",
            summary: "Set isInteractive and tintColor on the effect. There is no UIGlassEffect(glass:isInteractive:) initializer."
        )
        body("Style is chosen in init(style:). Changing regular versus clear replaces the effect. The isInteractive page does not describe the gesture.")

        host.translatesAutoresizingMaskIntoConstraints = false
        host.heightAnchor.constraint(equalToConstant: 120).isActive = true
        stack.addArrangedSubview(host)

        addToggle("Interactive", control: interactiveSwitch)
        addToggle("Clear style", control: clearSwitch)
        addToggle("Orange tint", control: tintSwitch)
        rebuild()
    }

    private func addToggle(_ title: String, control: UISwitch) {
        control.addTarget(self, action: #selector(rebuild), for: .valueChanged)
        let row = UIStackView(arrangedSubviews: [UILabel()])
        (row.arrangedSubviews[0] as? UILabel)?.text = title
        row.addArrangedSubview(control)
        row.axis = .horizontal
        stack.addArrangedSubview(row)
    }

    @objc private func rebuild() {
        panel?.removeFromSuperview()
        let next: UIVisualEffectView
        if #available(iOS 26.0, *) {
            let style: UIGlassEffect.Style = clearSwitch.isOn ? .clear : .regular
            let effect = UIGlassEffect(style: style)
            effect.isInteractive = interactiveSwitch.isOn
            effect.tintColor = tintSwitch.isOn ? .systemOrange : nil
            next = UIVisualEffectView(effect: effect)
        } else {
            next = UIVisualEffectView(effect: UIBlurEffect(style: .systemChromeMaterial))
        }
        let caption = UILabel()
        caption.text = "Sample"
        caption.translatesAutoresizingMaskIntoConstraints = false
        next.contentView.addSubview(caption)
        NSLayoutConstraint.activate([
            caption.centerXAnchor.constraint(equalTo: next.contentView.centerXAnchor),
            caption.centerYAnchor.constraint(equalTo: next.contentView.centerYAnchor)
        ])
        next.translatesAutoresizingMaskIntoConstraints = false
        host.addSubview(next)
        NSLayoutConstraint.activate([
            next.leadingAnchor.constraint(equalTo: host.leadingAnchor),
            next.trailingAnchor.constraint(equalTo: host.trailingAnchor),
            next.topAnchor.constraint(equalTo: host.topAnchor),
            next.bottomAnchor.constraint(equalTo: host.bottomAnchor)
        ])
        panel = next
    }
}
