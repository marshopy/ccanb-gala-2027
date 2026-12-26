// usage: osascript -l JavaScript render_text.js jobs.json
// jobs: [{out, w, h, items:[{text, font, size, color:[r,g,b,a], y (centre, from top), x (centre), stroke, glow, spacing}]}]
ObjC.import('AppKit'); ObjC.import('Foundation');
function run(argv) {
  const jobs = JSON.parse($.NSString.stringWithContentsOfFileEncodingError(argv[0], $.NSUTF8StringEncoding, null).js);
  const col = c => $.NSColor.colorWithSRGBRedGreenBlueAlpha(c[0], c[1], c[2], c[3]);
  for (const j of jobs) {
    const rep = $.NSBitmapImageRep.alloc.initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(null, j.w, j.h, 8, 4, true, false, $.NSCalibratedRGBColorSpace, 0, 0);
    $.NSGraphicsContext.saveGraphicsState;
    $.NSGraphicsContext.setCurrentContext($.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep));
    for (const t of j.items) {
      const font = $.NSFont.fontWithNameSize(t.font, t.size);
      if (font.isNil()) throw new Error('font not found: ' + t.font);
      const base = $.NSMutableDictionary.alloc.init;
      base.setObjectForKey(font, $.NSFontAttributeName);
      base.setObjectForKey(col(t.color), $.NSForegroundColorAttributeName);
      if (t.spacing) base.setObjectForKey($(t.spacing), $.NSKernAttributeName);
      const sh = $.NSShadow.alloc.init; sh.setShadowColor(col(t.glow || [0, 0, 0, 0.9])); sh.setShadowBlurRadius(t.blur || 6); sh.setShadowOffset($.NSMakeSize(0, 0));
      base.setObjectForKey(sh, $.NSShadowAttributeName);
      const s = $.NSString.stringWithString($(t.text)); const z = s.sizeWithAttributes(base); const p = $.NSMakePoint(t.x - z.width / 2, j.h - t.y - z.height / 2);
      if (t.stroke) {
        const o = $.NSMutableDictionary.dictionaryWithDictionary(base);
        o.setObjectForKey(col([0, 0, 0, 0.95]), $.NSForegroundColorAttributeName); o.setObjectForKey(col([0, 0, 0, 0.95]), $.NSStrokeColorAttributeName); o.setObjectForKey($(-t.stroke), $.NSStrokeWidthAttributeName);
        s.drawAtPointWithAttributes(p, o);
      }
      s.drawAtPointWithAttributes(p, base);
    }
    $.NSGraphicsContext.restoreGraphicsState;
    rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $()).writeToFileAtomically(j.out, true);
  }
  return 'rendered ' + jobs.length;
}
