import Foundation
import Vision
import CoreImage
import AppKit

// Batch Apple Vision person segmentation for video frame sequences (runs on Apple Neural Engine).
// Usage: roto_batch <in_frames_dir> <out_masks_dir>
guard CommandLine.arguments.count >= 3 else {
    fputs("Usage: roto_batch <in_dir> <out_dir>\n", stderr)
    exit(2)
}

let inDir = URL(fileURLWithPath: CommandLine.arguments[1])
let outDir = URL(fileURLWithPath: CommandLine.arguments[2])
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)

let files = (try? FileManager.default.contentsOfDirectory(at: inDir, includingPropertiesForKeys: nil))?
    .filter { $0.pathExtension.lowercased() == "png" || $0.pathExtension.lowercased() == "jpg" }
    .sorted { $0.lastPathComponent < $1.lastPathComponent } ?? []

let ctx = CIContext(options: [.useSoftwareRenderer: false])
let request = VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat = kCVPixelFormatType_OneComponent8

var count = 0
for url in files {
    autoreleasepool {
        guard let nsImg = NSImage(contentsOf: url),
              let cgImg = nsImg.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
            return
        }
        let handler = VNImageRequestHandler(cgImage: cgImg, options: [:])
        do {
            try handler.perform([request])
            guard let obs = request.results?.first as? VNPixelBufferObservation else { return }
            let maskCI = CIImage(cvPixelBuffer: obs.pixelBuffer)
            let sx = CGFloat(cgImg.width) / maskCI.extent.width
            let sy = CGFloat(cgImg.height) / maskCI.extent.height
            let scaled = maskCI.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
            guard let maskCG = ctx.createCGImage(scaled, from: CGRect(x: 0, y: 0, width: cgImg.width, height: cgImg.height)) else { return }
            let rep = NSBitmapImageRep(cgImage: maskCG)
            if let png = rep.representation(using: .png, properties: [:]) {
                let outURL = outDir.appendingPathComponent(url.deletingPathExtension().lastPathComponent + ".png")
                try png.write(to: outURL)
                count += 1
            }
        } catch {
            fputs("Err on \(url.lastPathComponent): \(error)\n", stderr)
        }
    }
}
print("roto_batch DONE: \(count)/\(files.count) masks")
