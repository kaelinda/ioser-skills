// UIScreen.main.bounds is mentioned in a comment, not executed.
/* outer /* UIScreen.main.scale */ still a comment */
let help = "UIScreen.main.bounds"
let rawHelp = #"UIDevice.current.userInterfaceIdiom"#
let detailedHelp = """
safeAreaInsets and applicationDidBecomeActive are documentation here.
"""
let live = "width: \(UIScreen.main.bounds.width)"
let rawLive = #"scale: \#(UIScreen.main.scale)"#
