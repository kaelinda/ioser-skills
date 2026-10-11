import UIKit

/// G4. `UIGlassContainerEffect.spacing` is a CGFloat. The property page does not define a merge threshold, and animating `effect` is not documented for glass.
final class G4ContainerController: StackPageController {
    private let host = UIView()
    private var container: UIVisualEffectView?
    private let slider = UISlider()

    init() { super.init(pageTitle: "G4 Glass container") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 4",
            summary: "Nest UIGlassEffect views in a UIGlassContainerEffect view’s contentView so they render as one combined effect."
        )
        body("Assigning a new effect when the slider moves updates spacing. The retrieved pages do not say that assignment is animated, so this page does not claim a morph.")

        host.translatesAutoresizingMaskIntoConstraints = false
        host.heightAnchor.constraint(equalToConstant: 88).isActive = true
        stack.addArrangedSubview(host)

        slider.minimumValue = 0
        slider.maximumValue = 32
        slider.value = 12
        slider.addTarget(self, action: #selector(applySpacing), for: .valueChanged)
        stack.addArrangedSubview(slider)
        applySpacing()
    }

    @objc private func applySpacing() {
        container?.removeFromSuperview()
        let panel: UIVisualEffectView
        if #available(iOS 26.0, *) {
            let effect = UIGlassContainerEffect()
            effect.spacing = CGFloat(slider.value)
            panel = UIVisualEffectView(effect: effect)
            addChip(to: panel, title: "A", leading: 12)
            addChip(to: panel, title: "B", leading: 110)
        } else {
            panel = UIVisualEffectView(effect: UIBlurEffect(style: .systemChromeMaterial))
        }
        panel.translatesAutoresizingMaskIntoConstraints = false
        host.addSubview(panel)
        NSLayoutConstraint.activate([
            panel.leadingAnchor.constraint(equalTo: host.leadingAnchor),
            panel.trailingAnchor.constraint(equalTo: host.trailingAnchor),
            panel.topAnchor.constraint(equalTo: host.topAnchor),
            panel.bottomAnchor.constraint(equalTo: host.bottomAnchor)
        ])
        container = panel
    }

    @available(iOS 26.0, *)
    private func addChip(to container: UIVisualEffectView, title: String, leading: CGFloat) {
        let chip = UIVisualEffectView(effect: UIGlassEffect(style: .regular))
        chip.translatesAutoresizingMaskIntoConstraints = false
        let label = UILabel()
        label.text = title
        label.translatesAutoresizingMaskIntoConstraints = false
        chip.contentView.addSubview(label)
        container.contentView.addSubview(chip)
        NSLayoutConstraint.activate([
            chip.leadingAnchor.constraint(equalTo: container.contentView.leadingAnchor, constant: leading),
            chip.centerYAnchor.constraint(equalTo: container.contentView.centerYAnchor),
            chip.widthAnchor.constraint(equalToConstant: 72),
            chip.heightAnchor.constraint(equalToConstant: 44),
            label.centerXAnchor.constraint(equalTo: chip.contentView.centerXAnchor),
            label.centerYAnchor.constraint(equalTo: chip.contentView.centerYAnchor)
        ])
    }
}
