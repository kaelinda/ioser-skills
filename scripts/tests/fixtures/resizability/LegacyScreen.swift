import UIKit

final class LegacyScreen: UIViewController {
    let thumbnail = UIImageView()
    private var initialBottomInset: CGFloat = 0

    override func viewDidLoad() {
        super.viewDidLoad()
        thumbnail.layer.contentsScale = UIScreen.main.scale
        initialBottomInset = view.safeAreaInsets.bottom
    }

    func availableWidth() -> CGFloat {
        UIScreen.main.bounds.width
    }

    func showSidebar() -> Bool {
        UIDevice.current.userInterfaceIdiom == .pad
    }
}
