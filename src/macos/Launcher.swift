import AppKit
import Foundation

let env = ProcessInfo.processInfo.environment
let home = FileManager.default.homeDirectoryForCurrentUser
let python = env["LEZIONI_MLX_PYTHON"].flatMap { $0.isEmpty ? nil : $0 }
    ?? home.appendingPathComponent("Library/Application Support/Trascrivi/Runtime MLX/bin/python").path
let app = NSApplication.shared
func fail(_ detail: String) -> Never {
    app.setActivationPolicy(.regular)
    app.activate(ignoringOtherApps: true)
    let alert = NSAlert()
    alert.messageText = "Trascrivi"
    alert.informativeText = detail
    alert.addButton(withTitle: "OK")
    alert.runModal()
    exit(1)
}
guard FileManager.default.isExecutableFile(atPath: python),
      let cli = Bundle.main.url(forResource: "lezioni", withExtension: "py") else {
    fail("Runtime non disponibile. Esegui ./setup-runtime.sh come indicato nel README.\n\nRuntime missing. Run ./setup-runtime.sh as described in the README.")
}
let process = Process()
process.executableURL = URL(fileURLWithPath: python)
process.arguments = ["-B", cli.path, "interfaccia"]
var childEnv = env
childEnv["LEZIONI_MLX_PYTHON"] = python
childEnv["PATH"] = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
process.environment = childEnv
let log = Pipe()
process.standardError = log
do {
    try process.run()
    // Drain stderr while Tk is running, so an error cannot block on a full pipe.
    while let chunk = try log.fileHandleForReading.read(upToCount: 8192), !chunk.isEmpty {}
    process.waitUntilExit()
    if process.terminationStatus != 0 {
        fail("L’interfaccia non si è avviata. Esegui il controllo indicato nel README.\n\nThe interface failed to start. See the README.")
    }
} catch { fail("Impossibile avviare l’interfaccia. Consulta il README.\n\nCould not launch the interface. See the README.") }
