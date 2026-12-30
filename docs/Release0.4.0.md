# wang-av 0.4.0

Additive release of the exact Wang 1.0.11 source checkpoint
c2029bc804c00ac1fd31eb2b48836edd8d807189. This checkpoint retains the newer exact WangJson pin
773cb30ac82968053c8108b3193bffce6f522b84. Dependency locks and codec
implementation remain unchanged; resource manifest and embedded metadata
report the new version and narrowly named additive capabilities. The historical
v0.3.0 tag is not moved.

The raw RGB24 AVI and raw ARGB MOV writers use explicit frame dimensions,
rational frame cadence, matte/alpha handling and bounded output. MOV
actual official Apple ARM64 strict/VM/WBC/native fixtures and independent
FFmpeg decode/sample timing are documented in [MovVerification.md](MovVerification.md).

The VP8 WebM mux accepts genuine already-encoded visible intra-only VP8
packets. The exact tiny source fixture, VM/WBC/native proof, independent
FFmpeg decode, 1ms timestamp quantization and seek proof are documented in
[WebmVerification.md](WebmVerification.md). This is a muxer, not a Wang video
codec encoder or lossy compression system. AVI/MOV are genuine raw video
containers; no H.264/VP9/AV1 encoding, generic audio/video rewrite, playback
hardware or other-target qualification is inferred.

Release metadata and embedded resource manifest agree on version 0.4.0 and
the three scoped additive capabilities. Actual Wang 1.0.11 package strict
check: 119 functions, zero diagnostics. The affected resource identity test
passed VM/WBC/native 1/1 each. Check receipt SHA-256
48af698121101f0e931805eaa7208c5bd323a00762e79c73e4937108744be304;
native resource receipt SHA-256
0886112b459a35fed3a9a26ae1cf96c02c9ec6d591c01a0d2bca5e9f13de919a.
