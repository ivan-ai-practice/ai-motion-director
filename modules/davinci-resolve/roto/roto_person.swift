import Foundation
import Vision
import CoreImage
import AppKit

guard CommandLine.arguments.count >= 3 else {
    fputs("Usage: roto_person <input_image> <output_mask_png>\n", stderr)
    exit(2)
}

let inPath = CommandLine.arguments[1]
let outPath = CommandLine.arguments[2]

guard let nsImg = NSImage(contentsOfFile: inPath),
      let cgImg = nsImg.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    fputs("Failed to load image: \(inPath)\n", stderr)
    exit(1)
}

let request = VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat = kCVPixelFormatType_OneComponent8

let handler = VNImageRequestHandler(cgImage: cgImg, options: [:])
do {
    try handler.perform([request])
    guard let obs = request.results?.first as? VNPixelBufferObservation else {
        fputs("No person segmentation result\n", stderr)
        exit(1)
    }
    let maskCI = CIImage(cvPixelBuffer: obs.pixelBuffer)
    let sx = CGFloat(cgImg.width) / maskCI.extent.width
    let sy = CGFloat(cgImg.height) / maskCI.extent.height
    let scaled = maskCI.transformed(by: CGAffineTransform(scaleX: sx, y: sy))

    let ctx = CIContext(options: [.useSoftwareRenderer: false])
    guard let maskCG = ctx.createCGImage(scaled, from: CGRect(x: 0, y: 0, width: cgImg.width, height: cgImg.height)) else {
        fputs("Failed to render mask CGImage\n", stderr)
        exit(1)
    }
    let rep = NSBitmapImageRep(cgImage: maskCG)
    guard let pngData = rep.representation(using: .png, properties: [:]) else {
        fputs("Failed to encode PNG\n", stderr)
        exit(1)
    }
    try pngData.write(to: URL(fileURLWithPath: outPath))
    print("OK mask: \(outPath) (\(cgImg.width)x\(cgImg.height))")
} catch {
    fputs("Vision error: \(error)\n", stderr)
    exit(1)
}
