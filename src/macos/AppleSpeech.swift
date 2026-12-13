import Foundation
import AVFoundation
import Speech

enum SpeechError: LocalizedError {
    case unsupported, notInstalled(String), arguments
    var errorDescription: String? {
        switch self {
        case .unsupported: return "Lingua non disponibile per Apple Speech su questo Mac."
        case .notInstalled(let language): return "La risorsa Apple non è pronta. Esegui: python3 lezioni.py prepara sistema --lingua \(language)"
        case .arguments: return "Uso: apple-speech check|prepare|transcribe <wav> [--lingua xx] | languages"
        }
    }
}

@main struct AppleSpeech {
    @available(macOS 26, *)
    static func execute() async throws {
        var args = CommandLine.arguments
        var language = "it"
        if args.count >= 4 && args[args.count - 2] == "--lingua" {
            language = args.removeLast()
            args.removeLast()
        }
        let locales = ["it":"it-IT", "en":"en-US", "fr":"fr-FR", "de":"de-DE",
                       "es":"es-ES", "pt":"pt-BR", "el":"el-GR", "nl":"nl-NL",
                       "pl":"pl-PL", "zh":"zh-CN", "ja":"ja-JP", "ko":"ko-KR",
                       "vi":"vi-VN", "ar":"ar-SA"]
        if args == [args[0], "languages"] {
            guard SpeechTranscriber.isAvailable else { throw SpeechError.unsupported }
            var supported: [String] = []
            for (code, identifier) in locales {
                if await SpeechTranscriber.supportedLocale(equivalentTo: Locale(identifier: identifier)) != nil {
                    supported.append(code)
                }
            }
            print(String(decoding: try JSONEncoder().encode(supported.sorted()), as: UTF8.self))
            return
        }
        guard args.count >= 2, let identifier = locales[language] else { throw SpeechError.arguments }
        let command = args[1]
        guard ((command == "check" || command == "prepare") && args.count == 2) ||
              (command == "transcribe" && args.count == 3 && !args[2].hasPrefix("--"))
        else { throw SpeechError.arguments }
        guard SpeechTranscriber.isAvailable,
              let locale = await SpeechTranscriber.supportedLocale(equivalentTo: Locale(identifier: identifier))
        else { throw SpeechError.unsupported }
        let transcriber = SpeechTranscriber(locale: locale, preset: .transcription)
        let added = try await AssetInventory.reserve(locale: locale)
        do {
            try await operate(args, transcriber: transcriber, language: language)
        } catch {
            if added { await AssetInventory.release(reservedLocale: locale) }
            throw error
        }
        // An explicitly prepared locale is retained for later reuse.
        if args[1] != "prepare" && added { await AssetInventory.release(reservedLocale: locale) }
    }

    @available(macOS 26, *)
    static func operate(_ args: [String], transcriber: SpeechTranscriber, language: String) async throws {
        if args[1] == "prepare" {
            if let request = try await AssetInventory.assetInstallationRequest(supporting: [transcriber]) {
                try await request.downloadAndInstall()
            }
        }
        guard await AssetInventory.status(forModules: [transcriber]) == .installed else {
            throw SpeechError.notInstalled(language)
        }
        if args[1] == "check" || args[1] == "prepare" { return }
        guard args[1] == "transcribe", args.count == 3 else { throw SpeechError.arguments }
        let audio = try AVAudioFile(forReading: URL(fileURLWithPath: args[2]))
        let analyzer = SpeechAnalyzer(modules: [transcriber])
        async let transcript: String = {
            var text = ""
            for try await result in transcriber.results where result.isFinal {
                text += String(result.text.characters)
            }
            return text
        }()
        if let end = try await analyzer.analyzeSequence(from: audio) {
            try await analyzer.finalizeAndFinish(through: end)
        } else {
            await analyzer.cancelAndFinishNow()
        }
        print(try await transcript)
    }

    static func main() async {
        do {
            if #available(macOS 26, *) { try await execute() }
            else { throw SpeechError.unsupported }
        } catch {
            FileHandle.standardError.write(Data((error.localizedDescription + "\n").utf8))
            exit(1)
        }
    }
}
