import UIKit

/// G6. System bars pick up the material. Share flags and `.prominent` are iOS 26.
final class G6SystemBarsController: StackPageController {
    private let shareSwitch = UISwitch()

    init() { super.init(pageTitle: "G6 System bars") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rules 1 and 7",
            summary: "Do not paint a custom bar background. hidesSharedBackground and Style.prominent opt an item out of the shared glass group."
        )
        body("configureWithDefaultBackground() resets the navigation appearance so a custom fill does not cover the system material.")

        let appearance = UINavigationBarAppearance()
        appearance.configureWithDefaultBackground()
        navigationItem.standardAppearance = appearance
        navigationItem.scrollEdgeAppearance = appearance
        navigationItem.compactAppearance = appearance

        shareSwitch.addTarget(self, action: #selector(refreshItems), for: .valueChanged)
        let row = UIStackView()
        row.axis = .horizontal
        let label = UILabel()
        label.text = "Hide shared background on Filter"
        row.addArrangedSubview(label)
        row.addArrangedSubview(shareSwitch)
        stack.addArrangedSubview(row)

        let showTabsButton = UIButton(type: .system)
        showTabsButton.setTitle("Show a tab bar without a custom background", for: .normal)
        showTabsButton.addTarget(self, action: #selector(showTabs), for: .touchUpInside)
        stack.addArrangedSubview(showTabsButton)
        refreshItems()
    }

    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)
        navigationController?.setToolbarHidden(false, animated: animated)
    }

    override func viewWillDisappear(_ animated: Bool) {
        super.viewWillDisappear(animated)
        navigationController?.setToolbarHidden(true, animated: animated)
    }

    @objc private func refreshItems() {
        let done = UIBarButtonItem(title: "Done", image: nil, primaryAction: UIAction { _ in }, menu: nil)
        let filter = UIBarButtonItem(title: "Filter", image: nil, primaryAction: UIAction { _ in }, menu: nil)
        let toolbarFilter = UIBarButtonItem(title: "Filter", image: nil, primaryAction: UIAction { _ in }, menu: nil)
        if #available(iOS 26.0, *) {
            done.style = .prominent
            filter.hidesSharedBackground = self.shareSwitch.isOn
            toolbarFilter.hidesSharedBackground = self.shareSwitch.isOn
        }
        navigationItem.rightBarButtonItems = [done, filter]
        toolbarItems = [
            .flexibleSpace(),
            toolbarFilter,
            .flexibleSpace()
        ]
    }

    @objc private func showTabs() {
        let tabs = UITabBarController()
        let first = UIViewController()
        first.view.backgroundColor = .systemBackground
        first.tabBarItem = UITabBarItem(title: "One", image: nil, selectedImage: nil)
        let second = UIViewController()
        second.view.backgroundColor = .secondarySystemBackground
        second.tabBarItem = UITabBarItem(title: "Two", image: nil, selectedImage: nil)
        tabs.viewControllers = [first, second]
        let appearance = UITabBarAppearance()
        appearance.configureWithDefaultBackground()
        tabs.tabBar.standardAppearance = appearance
        tabs.tabBar.scrollEdgeAppearance = appearance
        present(tabs, animated: true)
    }
}
