// Rozpoznání textu systémovou knihovnou Vision. Vstup: cesty k obrázkům; výstup: vedle nich .vis.txt (y, x, výška, text).
import Foundation
import Vision
import ImageIO
for p in CommandLine.arguments.dropFirst() {
  autoreleasepool {
    let u = URL(fileURLWithPath: p), out = u.deletingPathExtension().appendingPathExtension(u.pathExtension == "jpg" ? "barva.txt" : "vis.txt")
    if FileManager.default.fileExists(atPath: out.path) { return }
    guard let s = CGImageSourceCreateWithURL(u as CFURL, nil), let im = CGImageSourceCreateImageAtIndex(s, 0, nil) else { print("chyba", p); return }
    let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.recognitionLanguages = ["en-US"]; r.usesLanguageCorrection = true
    try? VNImageRequestHandler(cgImage: im).perform([r])
    let l = (r.results ?? []).map { o -> String in
      let b = o.boundingBox
      return String(format: "%.4f\t%.4f\t%.4f\t%.4f\t%@", 1 - b.midY, b.minX, b.maxX, b.height, o.topCandidates(1).first?.string ?? "") }
    try? l.joined(separator: "\n").write(to: out, atomically: true, encoding: .utf8)
  }
}
