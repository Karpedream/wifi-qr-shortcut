// Regenerates the logo and hero images: swift scripts/generate-images.swift
import AppKit
import CoreImage

let repository = "https://github.com/Karpedream/wifi-qr-shortcut"
let folder = URL(fileURLWithPath: "docs/images")
let space = CGColorSpace(name: CGColorSpace.sRGB)!

func color(_ hex: Int, _ alpha: CGFloat = 1) -> NSColor {
    NSColor(srgbRed: CGFloat(hex >> 16 & 255) / 255, green: CGFloat(hex >> 8 & 255) / 255, blue: CGFloat(hex & 255) / 255, alpha: alpha)
}

func rounded(_ rect: NSRect, _ radius: CGFloat) -> NSBezierPath {
    NSBezierPath(roundedRect: rect, xRadius: radius, yRadius: radius)
}

func render(_ name: String, width: Int, height: Int, draw: () -> Void) throws {
    let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                            space: space, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    NSGraphicsContext.current = NSGraphicsContext(cgContext: context, flipped: false)
    draw()
    try NSBitmapImageRep(cgImage: context.makeImage()!).representation(using: .png, properties: [:])!
        .write(to: folder.appendingPathComponent(name))
}

/// Three QR corners, with a Wi-Fi symbol in place of the fourth.
func drawLogo(in rect: NSRect) {
    NSGraphicsContext.saveGraphicsState()
    let transform = NSAffineTransform()
    transform.translateX(by: rect.minX, yBy: rect.minY)
    transform.scale(by: rect.width / 824)
    transform.concat()

    NSGradient(starting: color(0x25B8E8), ending: color(0x0B4FB3))!
        .draw(in: rounded(NSRect(x: 0, y: 0, width: 824, height: 824), 185), angle: -90)

    NSColor.white.set()
    for origin in [NSPoint(x: 150, y: 442), NSPoint(x: 442, y: 442), NSPoint(x: 150, y: 150)] {
        let ring = rounded(NSRect(x: origin.x + 21, y: origin.y + 21, width: 190, height: 190), 48)
        ring.lineWidth = 42
        ring.stroke()
        rounded(NSRect(x: origin.x + 76, y: origin.y + 76, width: 80, height: 80), 20).fill()
    }

    color(0xFFC94D).set()
    let base = NSPoint(x: 558, y: 178)
    NSBezierPath(ovalIn: NSRect(x: base.x - 28, y: base.y - 28, width: 56, height: 56)).fill()
    for radius in [96, 176] as [CGFloat] {
        let arc = NSBezierPath()
        arc.appendArc(withCenter: base, radius: radius, startAngle: 45, endAngle: 135)
        arc.lineWidth = 44
        arc.lineCapStyle = .round
        arc.stroke()
    }
    NSGraphicsContext.restoreGraphicsState()
}

func write(_ text: String, at point: NSPoint, size: CGFloat, weight: NSFont.Weight, ink: NSColor, centered: Bool = false) {
    let base = NSFont.systemFont(ofSize: size, weight: weight)
    let font = NSFont(descriptor: base.fontDescriptor.withDesign(.rounded)!, size: size)!
    let string = NSAttributedString(string: text, attributes: [.font: font, .foregroundColor: ink])
    string.draw(at: NSPoint(x: centered ? point.x - string.size().width / 2 : point.x, y: point.y))
}

/// The code opens this repository, so it is safe and useful to scan.
func drawQR(in rect: NSRect) {
    let filter = CIFilter(name: "CIQRCodeGenerator")!
    filter.setValue(Data(repository.utf8), forKey: "inputMessage")
    filter.setValue("M", forKey: "inputCorrectionLevel")
    let image = filter.outputImage!
    let context = NSGraphicsContext.current!.cgContext
    context.interpolationQuality = .none
    context.draw(CIContext().createCGImage(image, from: image.extent)!, in: rect)
    context.interpolationQuality = .high
}

try render("logo.png", width: 512, height: 512) {
    drawLogo(in: NSRect(x: 0, y: 0, width: 512, height: 512))
}

func renderHero(_ name: String, tagline: [String], title: String, subtitle: String) throws {
    try render(name, width: 1600, height: 1000) {
        rounded(NSRect(x: 0, y: 0, width: 1600, height: 1000), 48).addClip()
        NSGradient(starting: color(0x159FD6), ending: color(0x0A2F7A))!
            .draw(in: NSRect(x: 0, y: 0, width: 1600, height: 1000), angle: -50)

        let shadow = NSShadow()
        shadow.shadowColor = color(0x000000, 0.35)
        shadow.shadowBlurRadius = 50
        shadow.shadowOffset = NSSize(width: 0, height: -18)

        drawLogo(in: NSRect(x: 104, y: 664, width: 192, height: 192))
        write("Wi-Fi QR", at: NSPoint(x: 100, y: 478), size: 118, weight: .bold, ink: .white)
        write(tagline[0], at: NSPoint(x: 106, y: 400), size: 42, weight: .medium, ink: color(0xFFFFFF, 0.9))
        write(tagline[1], at: NSPoint(x: 106, y: 343), size: 42, weight: .medium, ink: color(0xFFFFFF, 0.9))

        var x: CGFloat = 106
        for device in ["iPhone", "iPad", "Mac"] {
            let width = CGFloat(device.count) * 19 + 60
            color(0xFFFFFF, 0.16).setFill()
            rounded(NSRect(x: x, y: 200, width: width, height: 76), 22).fill()
            write(device, at: NSPoint(x: x + width / 2, y: 218), size: 32, weight: .semibold, ink: .white, centered: true)
            x += width + 18
        }

        let card = NSRect(x: 960, y: 150, width: 540, height: 700)
        NSGraphicsContext.saveGraphicsState()
        shadow.set()
        NSColor.white.setFill()
        rounded(card, 56).fill()
        NSGraphicsContext.restoreGraphicsState()
        drawQR(in: NSRect(x: card.midX - 220, y: card.minY + 200, width: 440, height: 440))
        write(title, at: NSPoint(x: card.midX, y: card.minY + 116), size: 36, weight: .bold, ink: color(0x0A2F7A), centered: true)
        write(subtitle, at: NSPoint(x: card.midX, y: card.minY + 66), size: 27, weight: .medium, ink: color(0x5B6B85), centered: true)
    }
}

try renderHero("hero.png", tagline: ["Share your Wi-Fi with a quick scan,", "on iPhone or Android."],
               title: "Scan to get the shortcut", subtitle: "Install on iPhone, iPad or Mac")
try renderHero("hero.es.png", tagline: ["Comparte tu Wi-Fi con un escaneo,", "en iPhone o Android."],
               title: "Escanea para instalarlo", subtitle: "En iPhone, iPad o Mac")
