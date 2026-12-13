import Foundation
import AVFoundation
import CoreMedia

enum MediaError: LocalizedError {
    case usage, noAudio, invalidDuration, decoding
    var errorDescription: String? {
        switch self {
        case .usage: "Argomenti audio non validi."
        case .noAudio: "Il file non contiene una traccia audio leggibile da macOS."
        case .invalidDuration: "Non riesco a determinare la durata audio."
        case .decoding: "macOS non riesce a decodificare questa traccia."
        }
    }
}

func appendLE<T: FixedWidthInteger>(_ x: T, to data: inout Data) {
    var v = x.littleEndian
    withUnsafeBytes(of: &v) { data.append(contentsOf: $0) }
}

@main struct Media {
    static func main() async {
        do { try await run() }
        catch {
            FileHandle.standardError.write(Data((error.localizedDescription + "\n").utf8))
            exit(1)
        }
    }

    static func run() async throws {
        let args = CommandLine.arguments
        guard args.count == 3 || args.count == 6 else { throw MediaError.usage }
        let url = URL(fileURLWithPath: args[2])
        guard try url.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile == true else { throw MediaError.usage }
        let asset = AVURLAsset(url: url)
        guard let track = try await asset.loadTracks(withMediaType: .audio).first else { throw MediaError.noAudio }
        if args[1] == "duration", args.count == 3 {
            let time = try await track.load(.timeRange).duration.seconds
            guard time.isFinite, time > 0 else { throw MediaError.invalidDuration }
            print(time)
            return
        }
        guard args[1] == "wav", args.count == 6, let start = Double(args[4]), let length = Double(args[5]),
              start.isFinite, start >= 0, start < 1_000_000_000, length.isFinite, length > 0, length <= 60 else {
            throw MediaError.usage
        }
        let reader = try AVAssetReader(asset: asset)
        reader.timeRange = CMTimeRange(start: CMTime(seconds: start, preferredTimescale: 48000),
                                       duration: CMTime(seconds: length, preferredTimescale: 48000))
        let output = AVAssetReaderTrackOutput(track: track, outputSettings: [
            AVFormatIDKey: kAudioFormatLinearPCM,
            AVSampleRateKey: 16000,
            AVNumberOfChannelsKey: 1,
            AVLinearPCMBitDepthKey: 16,
            AVLinearPCMIsFloatKey: false,
            AVLinearPCMIsBigEndianKey: false,
            AVLinearPCMIsNonInterleaved: false
        ])
        guard reader.canAdd(output) else { throw MediaError.decoding }
        reader.add(output)
        guard reader.startReading() else { throw reader.error ?? MediaError.decoding }
        var pcm = Data()
        while let sample = output.copyNextSampleBuffer() {
            guard let format = CMSampleBufferGetFormatDescription(sample),
                  let spec = CMAudioFormatDescriptionGetStreamBasicDescription(format)?.pointee,
                  spec.mSampleRate == 16000, spec.mChannelsPerFrame == 1, spec.mBitsPerChannel == 16,
                  let block = CMSampleBufferGetDataBuffer(sample) else { throw MediaError.decoding }
            let size = CMBlockBufferGetDataLength(block)
            guard size >= 0, pcm.count + size <= 2_100_000 else { throw MediaError.decoding }
            var buf = Data(count: size)
            let status = buf.withUnsafeMutableBytes { raw -> OSStatus in
                guard let ptr = raw.baseAddress else { return size == 0 ? 0 : -1 }
                return CMBlockBufferCopyDataBytes(block, atOffset: 0, dataLength: size, destination: ptr)
            }
            guard status == 0 else { throw MediaError.decoding }
            pcm.append(buf)
        }
        guard reader.status == .completed, !pcm.isEmpty, pcm.count % 2 == 0 else {
            throw reader.error ?? MediaError.decoding
        }
        var file = Data("RIFF".utf8)
        appendLE(UInt32(36 + pcm.count), to: &file)
        file.append(contentsOf: "WAVEfmt ".utf8)
        appendLE(UInt32(16), to: &file)
        appendLE(UInt16(1), to: &file)
        appendLE(UInt16(1), to: &file)
        appendLE(UInt32(16000), to: &file)
        appendLE(UInt32(32000), to: &file)
        appendLE(UInt16(2), to: &file)
        appendLE(UInt16(16), to: &file)
        file.append(contentsOf: "data".utf8)
        appendLE(UInt32(pcm.count), to: &file)
        file.append(pcm)
        try file.write(to: URL(fileURLWithPath: args[3]), options: .atomic)
    }
}
