# Native media capability matrix (scoped evidence)

Container parsing/muxing is not codec decoding/encoding. “Actual” means bounded synthetic source/codec tests, not broad production compatibility, physical device performance or replacement of all FFmpeg features. `wang-av` uses Wang-native code and the locked Wang libraries; the developer's independent FFmpeg decoder is not in the runtime dependency graph. `v0.4.0` is immutable and predates the DC-only source stage.

| Domain | Format / profile | Encode / mux | Decode / demux | Evidence / boundary |
|---|---|---|---|---|
| Container | AVI 1.0 raw BGR24 | Actual bounded RGB24 video mux, explicit matte | No general AVI demux | Earlier tiny independent pixel/timing oracle; official installed 1×1 consumer |
| Container | QuickTime MOV raw ARGB32 | Actual bounded video-only mux | ISO BMFF box/metadata inspection, not sample demux | Independent 3×7×5 source pixel/timing oracle; exact rational FPS |
| Container | WebM / visible VP8 intra | Actual pre-encoded packet mux with finite Cues/SeekHead/Clusters | No WebM demux | Actual independent decoded packet stream and seek, quantized ms timestamps |
| Video codec | VP8 version-0 keyframe, I420 DC-only | Actual new source checkpoint | No Wang-native VP8 decoder | Two 32×32 actual Wang encoded packets, all three execution modes, independent exact decoded pixels; low-detail only, not tag v0.4.0 |
| Video codec | VP8 AC/inter, VP9, AV1 | Not qualified | Not qualified | Future practical prediction/transform/entropy/quality and decoder work |
| Video codec | H.264 / HEVC | Not implemented | H.264 Annex B/AVCC framing and SPS/PPS parameter inspection only; no pixels | No H.264/HEVC codec or patent clearance claim |
| Audio codec | AAC | Not implemented | ADTS/ASC parameter and frame inspection only; no PCM | No AAC spectral decoder or codec claim |
| Audio/container | PCM16 WAV | Actual bounded PCM writer | Existing checked RIFF/PCM header and samples | `wang-av` scoped; additional `wang-audio` independent APIs |
| Audio/container | WAV PCM8/16/24/32, IEEE float32 | Actual `wang-audio` v0.2.0 bounded Q31 conversion/writer | Actual same narrow mono/stereo profile 8–192 kHz | Exact tag 7fc3a774, 6 tests in each VM/WBC/native and five independent RIFF wires; full-window, no streaming/hardware |
| Audio codec | FLAC PCM16 constant/verbatim | Actual `wang-audio` development source c0eec721 | Actual same fixed-block profile | 5 tests in each execution mode; mono/stereo independently coded, CRC/MD5. Wider fixed/Rice decoder in separate development, no LPC/side stereo/general compression claim |
| Audio codec/container | Ogg/Opus, MP3, Vorbis | Not qualified here | Not qualified here | Ogg/Opus packet framing is distinct from sample decode |
| Image | JPEG baseline, lossless literal VP8L WebP | Actual restricted `wang-image` v0.2.0 | No JPEG/WebP decode claim | Independent small decoder evidence; low-compression WebP preserves hidden RGB at alpha0 |
| Image | BMP | Actual narrow raw RGB24/RGBA32 | Actual same restricted profiles | Independent public `wang-image` source d4c1ee59; not its earlier v0.2.0 tag |
| Image | PNG, TGA, GIF, HEIF/AVIF | No additional qualified scope here | No additional qualified scope here | Separate owner development, not inferred from headers |
| Transport | HTTP/TLS/H2/H3/QUIC/WebSocket | Existing independent scoped protocol libraries | Existing independent scoped protocol libraries | No streaming media protocol support implied; see `proxysss-wang` and exact Wang provider receipts |
| Streaming | HLS/DASH, fMP4/WebM incremental, RTMP/RTSP/WebRTC | Not qualified in this exact source checkpoint | Not qualified in this exact source checkpoint | Dedicated bounded manifest/segment/accounting/cancel/transport work; no DRM or encryption claim |

Historical `wang-mpeg` external Rust command helpers are not Wang-native codec support and are not a hidden fallback. New media paths refuse unsupported codecs explicitly; no user-side FFmpeg executable or system C toolchain is needed by these actual pure Wang source profiles. Do not substitute a container header, metadata probe or OS decoder for a claimed Wang-native codec. Other independent libraries maintain their own exact version/receipt scope.
