import Foundation
import AVFoundation

enum RecorderError: LocalizedError {
    case usage, denied, startFailed, recordingFailed, exists
    var errorDescription: String? {
        switch self {
        case .usage: return "Scegli un file di destinazione .m4a."
        case .denied: return "Microfono non autorizzato. Apri Impostazioni di Sistema > Privacy e sicurezza > Microfono."
        case .startFailed: return "Non riesco ad avviare il microfono."
        case .recordingFailed: return "La registrazione è vuota o non è stato possibile salvarla."
        case .exists: return "Il file esiste già e non è stato sovrascritto."
        }
    }
}

@main struct Recorder {
    static func report(_ value: [String: Any]) {
        guard let data = try? JSONSerialization.data(withJSONObject: value) else { return }
        FileHandle.standardOutput.write(data + Data([10]))
    }

    static func execute() async throws {
        guard CommandLine.arguments.count == 2 else { throw RecorderError.usage }
        if CommandLine.arguments[1] == "--probe" {
            report(["stato":"ok","microfono":AVCaptureDevice.authorizationStatus(for: .audio).rawValue])
            return
        }
        let dest = URL(fileURLWithPath: CommandLine.arguments[1])
        guard dest.pathExtension.lowercased() == "m4a" else { throw RecorderError.usage }
        let fm = FileManager.default
        guard !fm.fileExists(atPath: dest.path) else { throw RecorderError.exists }
        switch AVCaptureDevice.authorizationStatus(for: .audio) {
        case .authorized: break
        case .notDetermined:
            guard await AVCaptureDevice.requestAccess(for: .audio) else { throw RecorderError.denied }
        default: throw RecorderError.denied
        }

        let part = dest.deletingLastPathComponent()
            .appendingPathComponent(".registrazione-" + UUID().uuidString + ".m4a")
        defer { try? fm.removeItem(at: part) }
        let settings: [String: Any] = [
            AVFormatIDKey: Int(kAudioFormatMPEG4AAC),
            AVSampleRateKey: 44100.0,
            AVNumberOfChannelsKey: 1,
            AVEncoderAudioQualityKey: AVAudioQuality.high.rawValue,
            AVEncoderBitRateKey: 96000
        ]
        let recording = try AVAudioRecorder(url: part, settings: settings)
        guard recording.prepareToRecord() && recording.record() else { throw RecorderError.startFailed }
        report(["evento":"registrazione_avviata"])
        // Wait off the main executor, keeping audio service callbacks responsive.
        let stop: String? = await withCheckedContinuation { continuation in
            DispatchQueue.global(qos: .userInitiated).async {
                continuation.resume(returning: readLine())
            }
        }
        let duration = recording.currentTime
        recording.stop()
        guard stop != nil else { report(["stato":"annullata"]); return }
        let attrs = try fm.attributesOfItem(atPath: part.path)
        guard duration > 0.1, ((attrs[.size] as? NSNumber)?.intValue ?? 0) > 1000 else {
            throw RecorderError.recordingFailed
        }
        guard !fm.fileExists(atPath: dest.path) else { throw RecorderError.exists }
        try fm.moveItem(at: part, to: dest)
        report(["stato":"ok","audio":dest.path,"secondi":duration])
    }

    static func main() async {
        do { try await execute() }
        catch {
            report(["stato":"errore","errore":error.localizedDescription])
            exit(1)
        }
    }
}
