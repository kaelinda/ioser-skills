import SwiftUI

struct DemoMenu: View {
    var body: some View {
        List {
            Section("App Resizability") {
                link("S-R1 Keep your place", SR1StatePreservation())
            }
            Section("Liquid Glass") {
                link("S-G1 Custom glass", SG1CustomGlass())
                link("S-G2 Buttons", SG2Buttons())
                link("S-G3 Container", SG3Container())
                link("S-G4 Bars", SG4Bars())
                link("S-G5 Background extension", SG5BackgroundExtension())
            }
            Section("iPhone Duo") {
                link("S-D1 Geometry", SD1Geometry())
                link("S-D2 Reserved regions", SD2ReservedRegions())
                link("S-D3 Arrangement", SD3Arrangement())
                link("S-D4 Hinge", SD4Hinge())
                link("S-D5 Vertical toolbar", SD5VerticalToolbar())
            }
        }
        .navigationTitle("SwiftUI Demo")
    }

    private func link<Destination: View>(_ title: String, _ destination: Destination) -> some View {
        NavigationLink(title) { destination }
    }
}
