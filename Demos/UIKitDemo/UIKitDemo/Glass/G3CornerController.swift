import UIKit

/// G3. Corners go through `cornerConfiguration` (iOS 26). Whether `layer.cornerRadius` still clips glass is not stated in the docs retrieved, so this page does not claim that.
final class G3CornerController: StackPageController {
    private let host = UIView()
    private var panel: UIView?
    private let radiusReadout = UILabel()
    private let modes = UISegmentedControl(items: ["Fixed", "Capsule", "Concentric"])

    init() { super.init(pageTitle: "G3 Corners") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 5",
            summary: "Use UIView.cornerConfiguration and UICornerConfiguration. The type is not UIViewCornerConfiguration."
        )
        body("A community note says layer.cornerRadius stopped affecting glass after an early beta. That behavior is not on the UIGlassEffect or cornerConfiguration pages, so it stays unverified here.")

        host.translatesAutoresizingMaskIntoConstraints = false
        host.heightAnchor.constraint(equalToConstant: 120).isActive = true
        stack.addArrangedSubview(host)

        modes.selectedSegmentIndex = 0
        modes.addTarget(self, action: #selector(applyMode), for: .valueChanged)
        stack.addArrangedSubview(modes)

        radiusReadout.numberOfLines = 0
        radiusReadout.font = .preferredFont(forTextStyle: .footnote)
        stack.addArrangedSubview(radiusReadout)
        applyMode()
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        refreshRadius()
    }

    @objc private func applyMode() {
        panel?.removeFromSuperview()
        let next: UIView
        if #available(iOS 26.0, *) {
            let effectView = UIVisualEffectView(effect: UIGlassEffect(style: .regular))
            switch modes.selectedSegmentIndex {
            case 1:
                effectView.cornerConfiguration = .capsule(maximumRadius: 28)
            case 2:
                effectView.cornerConfiguration = .uniformCorners(radius: .containerConcentric(minimum: 8))
            default:
                effectView.cornerConfiguration = .uniformCorners(radius: .fixed(16))
            }
            next = effectView
        } else {
            let box = UIView()
            box.backgroundColor = .secondarySystemFill
            box.layer.cornerRadius = 16
            next = box
        }
        next.translatesAutoresizingMaskIntoConstraints = false
        host.addSubview(next)
        NSLayoutConstraint.activate([
            next.leadingAnchor.constraint(equalTo: host.leadingAnchor, constant: 24),
            next.trailingAnchor.constraint(equalTo: host.trailingAnchor, constant: -24),
            next.topAnchor.constraint(equalTo: host.topAnchor),
            next.bottomAnchor.constraint(equalTo: host.bottomAnchor)
        ])
        panel = next
        refreshRadius()
    }

    private func refreshRadius() {
        guard let panel else { return }
        if #available(iOS 26.0, *) {
            let radius = panel.effectiveRadius(corner: .allCorners)
            radiusReadout.text = String(format: "effectiveRadius(.allCorners) = %.1f pt", radius)
        } else {
            radiusReadout.text = "effectiveRadius(corner:) needs iOS 26. The fallback uses a plain fill."
        }
    }
}
