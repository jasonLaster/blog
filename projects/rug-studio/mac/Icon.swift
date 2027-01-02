import AppKit
// Render the same interlaced mark as the website at every macOS icon size.
let target = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory:true)
try FileManager.default.createDirectory(at:target,withIntermediateDirectories:true)
for size in [16,32,128,256,512] {
    for scale in [1,2] {
        let n = size * scale
        let bitmap = NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:n,pixelsHigh:n,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
        NSGraphicsContext.saveGraphicsState()
        let gc = NSGraphicsContext(bitmapImageRep:bitmap)!
        NSGraphicsContext.current = gc
        let ctx = gc.cgContext
        ctx.scaleBy(x:CGFloat(n)/1024, y:CGFloat(n)/1024)
        ctx.saveGState()
        ctx.setShadow(offset:CGSize(width:0,height:-10),blur:20,color:NSColor.black.withAlphaComponent(0.18).cgColor)
        let tile = NSBezierPath(roundedRect:NSRect(x:100,y:100,width:824,height:824),xRadius:184,yRadius:184)
        NSColor.white.setFill()
        tile.fill()
        ctx.restoreGState()
        NSGradient(starting:NSColor(srgbRed:0.19,green:0.31,blue:0.45,alpha:1),ending:NSColor(srgbRed:0.082,green:0.145,blue:0.235,alpha:1))!.draw(in:tile,angle:-85)
        ctx.translateBy(x:512,y:507)
        ctx.scaleBy(x:17,y:-17)
        ctx.translateBy(x:-19,y:-19)
        NSColor.white.setStroke()
        for coords in [[3,15,15,3,19,7],[23,11,30,18],[3,23,15,11,26,22],[8,26,15,19,26,30],[11,30,15,34,19,30],[23,26,35,14],[15,26,23,34,35,22],[11,15,23,3,35,15]] {
            let path = NSBezierPath()
            path.lineCapStyle = .round
            path.lineJoinStyle = .round
            path.lineWidth = 3.3
            for i in stride(from:0,to:coords.count,by:2) {
                let v = NSPoint(x:coords[i],y:coords[i+1])
                if i==0 {path.move(to:v)} else {path.line(to:v)}
            }
            path.stroke()
        }
        gc.flushGraphics()
        NSGraphicsContext.restoreGraphicsState()
        let file = "icon_\(size)x\(size)" + (scale>1 ? "@2x":"") + ".png"
        try bitmap.representation(using:.png,properties:[:])!.write(to:target.appendingPathComponent(file))
    }
}
