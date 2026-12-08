// Acha o centro do rosto em imagens 1920x1080 (Vision do macOS). Uso: swift rosto.swift img1.jpg img2.jpg ...
// Imprime "cx cy altura" de cada imagem (o maior rosto). O rosto.py tira a mediana.
import Vision
import AppKit

for p in CommandLine.arguments.dropFirst() {
  guard let img = NSImage(contentsOfFile: p) else { continue }
  var r = CGRect(origin: .zero, size: img.size)
  guard let cg = img.cgImage(forProposedRect: &r, context: nil, hints: nil) else { continue }
  let q = VNDetectFaceRectanglesRequest()
  try? VNImageRequestHandler(cgImage: cg).perform([q])
  if let f = (q.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }) {
    let b = f.boundingBox
    print(String(format: "%.0f %.0f %.0f", b.midX * 1920, (1 - b.midY) * 1080, b.height * 1080))
  }
}
