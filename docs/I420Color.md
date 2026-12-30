# Tight RGBA8 to I420 (BT.601 limited integer profile)

`Av.Rgba8ToI420Bt601Limited(rgba,width,height,matteRgb,maxPixels,maxOutputBytes)`
accepts exact tight top-down straight RGBA8, even positive dimensions,
caller matte RGB24 and explicit input-pixel/output-byte limits. Pixels ≤16,777,216,
no odd/strided/premultiplied interpretation or implicit crop. Alpha composited
with `(value*a+matte*(255-a)+127)/255` integer rounding per source channel.
Y uses `(66R+129G+25B+128)/256+16`; U/V apply the declared integer BT.601
basis to sums of each 2×2 block, then one signed nearest rounding (positive
bias form mathematically equivalent to floor), producing Y16..235 and UV16..240.
The returned I420 planes are Y then U then V with no padding. Output detached;
no effect on rejection or input mutation. The VP8 encoder separately requires
16-aligned geometry. This is conversion, not a codec, full colour management,
HDR, chroma siting or physical display qualification. Game/RTMP callers must
make their own explicit signalling and PTS timescale decision.

Actual official Wang1.0.11 Mac ARM64 stock0 strict0 372 functions/19 modules,
two affected cases each Source/WBC/native, zero skipped/unsupported. Exact
mixed matte/alpha and black/white/red/blue/transparent, geometry/input/matte,
pixel/output cap and input immutability controls. Independent pure Python
integer oracle seven fixtures, Wang source/native byte-identical including
16×16 odd-chroma/alpha SHA256
f7bf6f66066261d7e4133718c9f52c1c4ce80a9c8a3bcba09cef48226fdd03f3.
Exact combined output SHA256
7ad33441a11aad73303e0b11e956f8ad3d53ccf608b5227cf490d8a36c84f11d.
See I420ColorReceipt.json and developer-only oracle. Immutable root v0.6.0
predates this source.
