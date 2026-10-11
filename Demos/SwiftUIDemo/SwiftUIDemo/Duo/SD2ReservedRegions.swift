import SwiftUI

/// S-D2. Reserved regions are read from `GeometryProxy`, not from an unverified view modifier.
struct SD2ReservedRegions: View {
    var body: some View {
        DemoPage(
            title: "S-D2 Reserved regions",
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 3",
            summary: "GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:) is the documented SwiftUI query. A view modifier named reservedRegions was not on the pages retrieved."
        ) {
            // TODO: compiler(>=6.4) is an unconfirmed threshold. See DuoCompilerGuardNote.
            #if compiler(>=6.4)
            if #available(iOS 27.1, *) {
                ReservedRegionProbe()
            } else {
                RequiresXcode271View(page: "S-D2 Reserved regions")
            }
            #else
            RequiresXcode271View(page: "S-D2 Reserved regions")
            #endif
        }
    }
}

#if compiler(>=6.4)
@available(iOS 27.1, *)
private struct ReservedRegionProbe: View {
    var body: some View {
        GeometryReader { proxy in
            let divisions = proxy.reservedRegions(kind: .division, options: .includeInactive)
            let occlusions = proxy.reservedRegions(kind: .occlusion)
            ScrollView {
                VStack(alignment: .leading, spacing: 8) {
                    Text(DuoCompilerGuardNote.text)
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                    Text("Division \(divisions.count)")
                    ForEach(Array(divisions.enumerated()), id: \.offset) { _, region in
                        Text(line(region))
                    }
                    Text("Occlusion \(occlusions.count)")
                    ForEach(Array(occlusions.enumerated()), id: \.offset) { _, region in
                        Text(line(region))
                    }
                    if divisions.isEmpty && occlusions.isEmpty {
                        Text("No reserved regions intersect this view.")
                    }
                }
            }
        }
        .frame(minHeight: 220)
    }

    private func line(_ region: ReservedRegion) -> String {
        let frame = region.frame
        return String(
            format: "%.0f×%.0f active=%@",
            frame.width,
            frame.height,
            region.isActive ? "yes" : "no"
        )
    }
}
#endif
