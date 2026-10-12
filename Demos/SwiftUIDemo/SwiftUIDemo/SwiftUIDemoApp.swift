import SwiftUI

@main
struct SwiftUIDemoApp: App {
    var body: some Scene {
        WindowGroup {
            NavigationStack {
                DemoMenu()
            }
        }
    }
}
