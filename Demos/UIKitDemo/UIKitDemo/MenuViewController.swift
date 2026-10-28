import UIKit

final class MenuViewController: UITableViewController {
    private struct Item {
        let title: String
        let make: () -> UIViewController
    }

    private let sections: [(String, [Item])] = [
        ("App Resizability", [
            Item(title: "R1 Keep your place", make: { R1StatePreservationController() })
        ]),
        ("Liquid Glass", [
            Item(title: "G1 Basic glass", make: { G1BasicGlassController() }),
            Item(title: "G2 Interactive glass", make: { G2InteractiveGlassController() }),
            Item(title: "G3 Corners", make: { G3CornerController() }),
            Item(title: "G4 Glass container", make: { G4ContainerController() }),
            Item(title: "G5 Glass buttons", make: { G5GlassButtonsController() }),
            Item(title: "G6 System bars", make: { G6SystemBarsController() }),
            Item(title: "G7 Scroll edge", make: { G7ScrollEdgeController() }),
            Item(title: "G8 Background extension", make: { G8BackgroundExtensionController() }),
            Item(title: "G9 Accessibility", make: { G9AccessibilityController() })
        ]),
        ("iPhone Duo", [
            Item(title: "D1 Scene geometry", make: { D1GeometryController() }),
            Item(title: "D2 Size class", make: { D2TraitsController() }),
            Item(title: "D3 Reserved regions", make: { D3ReservedRegionsPage.make() }),
            Item(title: "D4 Split arrangement", make: { D4SplitArrangementPage.make() }),
            Item(title: "D5 Overlay arrangement", make: { D5OverlayArrangementPage.make() }),
            Item(title: "D6 Vertical bar", make: { D6VerticalBarPage.make() }),
            Item(title: "D7 Camera rotation", make: { D7CameraRotationController() }),
            Item(title: "D8 Hinge", make: { D8HingeBridgeController() })
        ])
    ]

    init() {
        super.init(style: .insetGrouped)
        title = "UIKit Demo"
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) {
        fatalError("init(coder:) is not used")
    }

    override func numberOfSections(in tableView: UITableView) -> Int { sections.count }

    override func tableView(_ tableView: UITableView, numberOfRowsInSection section: Int) -> Int {
        sections[section].1.count
    }

    override func tableView(_ tableView: UITableView, titleForHeaderInSection section: Int) -> String? {
        sections[section].0
    }

    override func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {
        let cell = tableView.dequeueReusableCell(withIdentifier: "page")
            ?? UITableViewCell(style: .default, reuseIdentifier: "page")
        cell.textLabel?.text = sections[indexPath.section].1[indexPath.row].title
        cell.accessoryType = .disclosureIndicator
        return cell
    }

    override func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        let page = sections[indexPath.section].1[indexPath.row].make()
        navigationController?.pushViewController(page, animated: true)
    }
}
