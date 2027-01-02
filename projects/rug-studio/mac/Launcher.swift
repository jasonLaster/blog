import AppKit
import Foundation

// Handles only the viewer's state. This never accepts a command, filename,
// destination URL, automatic Blender job, or network address from a link.
func selection(_ url: URL) -> String? {
    guard url.scheme == "diningrugstudio", url.host == "view",
          let parts = URLComponents(url: url, resolvingAgainstBaseURL: false),
          let items = parts.queryItems, items.count <= 16 else { return nil }
    let keys: Set<String> = ["rug","left","light","view","compare","split","mode","az","z","zoom","u","v","reach"]
    let valid = items.filter { item in
        guard keys.contains(item.name), let value = item.value, value.count <= 24 else { return false }
        return value.allSatisfy { $0.isASCII && ($0.isLetter || $0.isNumber || "-_.".contains($0)) }
    }
    var safe = URLComponents()
    safe.queryItems = valid
    return safe.percentEncodedQuery
}

final class ViewerApp: NSObject, NSApplicationDelegate {
    let process = Process()
    let output = Pipe()
    var status: NSStatusItem?
    var home: URL?
    var pending: String?
    var stopping = false
    var log: FileHandle?

    func applicationDidFinishLaunching(_ notification: Notification) {
        let item = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        item.button?.image = NSImage(systemSymbolName: "cube", accessibilityDescription: "Rug Studio")
        item.button?.toolTip = "Rug Studio"
        let menu = NSMenu()
        let open = menu.addItem(withTitle: "Open Rug Studio", action: #selector(show), keyEquivalent: "o")
        open.target = self
        menu.addItem(.separator())
        menu.addItem(withTitle: "Quit Rug Studio", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        item.menu = menu
        status = item
        guard let root = Bundle.main.resourceURL else { fail(); return }
        let server = root.appendingPathComponent("server.py")
        process.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
        process.arguments = ["-IBu", server.path, "--no-open"]
        process.currentDirectoryURL = root
        process.standardOutput = output
        let logURL = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Logs/Rug Studio.log")
        try? Data().write(to: logURL)
        log = try? FileHandle(forWritingTo: logURL)
        if let log { process.standardError = log }
        process.terminationHandler = { [weak self] p in
            DispatchQueue.main.async {
                guard let self, !self.stopping else { return }
                if p.terminationStatus != 0 || self.home == nil { self.fail() }
                else { NSApp.terminate(nil) }
            }
        }
        do { try process.run() } catch { fail(); return }
        DispatchQueue.global().async { [weak self] in
            guard let self else { return }
            let data = self.output.fileHandleForReading.availableData
            let firstLine = String(decoding: data, as: UTF8.self).split(whereSeparator: \.isNewline).first.map(String.init)
            DispatchQueue.main.async {
                guard self.process.isRunning, !self.stopping else { return }
                guard let firstLine, let url = URL(string: firstLine),
                      url.host == "127.0.0.1", url.port != nil, url.scheme == "http" else { self.fail(); return }
                self.home = url
                self.show()
            }
        }
    }

    @objc func show() {
        guard let home, var launch = URLComponents(url: home, resolvingAgainstBaseURL: false) else { return }
        if let pending { launch.percentEncodedFragment = pending }
        self.pending = nil
        if let url = launch.url { NSWorkspace.shared.open(url) }
    }
    func application(_ application: NSApplication, open urls: [URL]) {
        guard let last = urls.compactMap(selection).last else { return }
        pending = last
        if home != nil { show() }
    }
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows: Bool) -> Bool {
        show()
        return false
    }
    func applicationWillTerminate(_ notification: Notification) {
        stopping = true
        if process.isRunning { process.terminate(); process.waitUntilExit() }
        try? log?.close()
    }
    func fail() {
        guard !stopping else { return }
        stopping = true
        let alert = NSAlert()
        alert.messageText = "Rug Studio couldn’t start"
        alert.informativeText = "Check that the Mac has Python 3 and that the app is intact. Details are in ~/Library/Logs/Rug Studio.log."
        NSApp.activate(ignoringOtherApps: true)
        alert.runModal()
        NSApp.terminate(nil)
    }
}

if CommandLine.arguments.count > 1, CommandLine.arguments[1] == "--check" {
    guard let root = Bundle.main.resourceURL else { exit(1) }
    for name in ["room", "live_render", "cycles_scene", "woven", "fringe", "dining", "piano", "buffet", "lounge", "side_hall", "joinery", "finishes", "millwork", "mural", "final_details"] {
        let file = root.appendingPathComponent("engine/\(name).py")
        guard FileManager.default.isReadableFile(atPath: file.path) else { throw CocoaError(.fileReadNoSuchFile) }
    }
    let url = URL(string:"diningrugstudio://view?rug=gray&light=sunny&view=windows&az=-44.5&extra=unused")!
    guard selection(url) == "rug=gray&light=sunny&view=windows&az=-44.5",
          selection(URL(string:"diningrugstudio://view?rug=lahjargold&left=lahjarnavy&compare=1&split=0.5")!) == "rug=lahjargold&left=lahjarnavy&compare=1&split=0.5",
          selection(URL(string:"https://example.org/")!) == nil else { exit(2) }
    let p = Process()
    p.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
    p.arguments = ["-IBu",root.appendingPathComponent("server.py").path,"--no-open"]
    let pipe = Pipe()
    p.standardOutput = pipe
    try p.run()
    let data = pipe.fileHandleForReading.availableData
    let first = String(decoding: data, as: UTF8.self).trimmingCharacters(in: .whitespacesAndNewlines)
    defer { if p.isRunning { p.terminate(); p.waitUntilExit() } }
    guard let url = URL(string:first),url.host == "127.0.0.1",url.port != nil else { throw CocoaError(.fileReadCorruptFile) }
    let html = try String(contentsOf:url,encoding:.utf8)
    let api = try String(contentsOf:url.appendingPathComponent("api/status"),encoding:.utf8)
    guard html.contains("Rug Studio"),api.contains("true") else {throw CocoaError(.fileReadUnknown)}
    print("Bundle, deep link, web service, HTML and Blender check passed.")
} else {
    let app = NSApplication.shared
    let delegate = ViewerApp()
    app.setActivationPolicy(.accessory)
    app.delegate = delegate
    app.run()
}
