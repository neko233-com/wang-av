# Native media capability matrix (scoped evidence)

Container parsing/muxing is not codec decoding/encoding. “Actual” means bounded synthetic source/codec tests, not broad production compatibility, physical device performance or replacement of all FFmpeg features. `wang-av` uses Wang-native code and the locked Wang libraries; the developer's independent FFmpeg decoder is not in the runtime dependency graph. `v0.4.0` is immutable and predates the DC-only source stage.

| Domain | Format / profile | Encode / mux | Decode / demux | Evidence / boundary |
|---|---|---|---|---|
| Container | AVI 1.0 raw BGR24 | Actual bounded RGB24 video mux, explicit matte | No general AVI demux | Earlier tiny independent pixel/timing oracle; official installed 1×1 consumer |
| Container | QuickTime MOV raw ARGB32 | Actual bounded video-only mux | ISO BMFF box/metadata inspection, not sample demux | Independent 3×7×5 source pixel/timing oracle; exact rational FPS |
| Container | WebM / visible VP8 intra | Actual pre-encoded packet mux with finite Cues/SeekHead/Clusters | No WebM demux | Actual independent decoded packet stream and seek, quantized ms timestamps |
| Video codec | VP8 version-0 keyframe, I420 DC-only | Actual new source checkpoint | No Wang-native VP8 decoder | Two 32×32 actual Wang encoded packets, all three execution modes, independent exact decoded pixels; low-detail only, not tag v0.4.0 |
| Video codec | VP8 version-0 independent intra keyframe, DC+AC | Actual new source stage | No Wang-native VP8 decoder | Three 32×32 actual Wang packets, exact independent reconstruction from IVF/WebM; no inter/filter/quality/throughput generalization |
| Video codec | VP8 inter, VP9, AV1 | Not qualified | Not qualified | Future practical prediction/quality and decoder work |
| Video codec | H.264 / HEVC | Not implemented | H.264 Annex B/AVCC framing and SPS/PPS parameter inspection only; no pixels | No H.264/HEVC codec or patent clearance claim |
| Audio codec | AAC | Not implemented | ADTS/ASC parameter and frame inspection only; no PCM | No AAC spectral decoder or codec claim |
| Audio/container | PCM16 WAV | Actual bounded PCM writer | Existing checked RIFF/PCM header and samples | `wang-av` scoped; additional `wang-audio` independent APIs |
| Audio/container | WAV PCM8/16/24/32, IEEE float32 | Actual `wang-audio` v0.2.0 bounded Q31 conversion/writer | Actual same narrow mono/stereo profile 8–192 kHz | Exact tag 7fc3a774, 6 tests in each VM/WBC/native and five independent RIFF wires; full-window, no streaming/hardware |
| Audio codec | FLAC PCM16 | Actual bounded constant/verbatim encoder | Actual constant/verbatim and fixed/Rice decoder orders0–4, Rice4/5 | `wang-audio` v0.3.0 exact tag03f90adb,17 tests each VM/WBC/native and six independent PCM fixtures. No LPC/side stereo/variable-block/general compression claim |
| Audio container | Ogg/Opus mapping0 mono/stereo | No mux in this source scope | Actual bounded complete single-stream Ogg demux; CRC/lacing/continuation/sequence/EOS and Opus TOC/header/granule metadata | `wang-audio` development e44bb8ce,7 tests each VM/WBC/native; no PCM/Opus DSP or general stream claim; not its v0.3.0 tag |
| Audio codec | Opus, MP3, Vorbis | Not qualified here | Not qualified here | Ogg/Opus packet framing is distinct from sample decode |
| Image | JPEG baseline, lossless literal VP8L WebP | Actual restricted `wang-image` v0.2.0 | No JPEG/WebP decode claim | Independent small decoder evidence; low-compression WebP preserves hidden RGB at alpha0 |
| Image | BMP | Actual narrow raw RGB24/RGBA32 | Actual same restricted profiles | Independent public `wang-image` source d4c1ee59; not its earlier v0.2.0 tag |
| Image | PNG, TGA, GIF, HEIF/AVIF | No additional qualified scope here | No additional qualified scope here | Separate owner development, not inferred from headers |
| Transport | HTTP/TLS/H2/H3/QUIC/WebSocket | Existing independent scoped protocol libraries | Existing independent scoped protocol libraries | No streaming media protocol support implied; see `proxysss-wang` and exact Wang provider receipts |
| Streaming transport | Independent fixed-length IPv4 HTTP segment fetch | No broadcast/upload | Actual native 200/206 exact range, bounded read/backpressure/clock/cancel | Optional streaming package; 4×VM/WBC/native and real 8-case localhost peer, no HTTPS/HLS integration claim |
| Streaming manifest | HLS RFC8216 bounded subset | No playlist generation or fetch | Actual master/media parser, exact integer μs, sequence/discontinuity/ranges/map, explicit codec-qualified variant selection | 3 tests each VM/WBC/native; no transport, encryption or LL-HLS claim |
| Streaming container | ISO BMFF top-level atom framing | Not a mux | Bounded incremental header/spans; 32/64-bit, UUID, EOF size0 | Actual package3×VM/WBC/native; no media sample demux or codec claims |
| Streaming container | fMP4 single-track/single-run sample metadata | Not a mux | Exact contiguous moof/mdat offsets, sizes, DTS/PTS, durations & flags | Actual two-packet synthetic MP4 independent extraction/time proof, no full sample demux/codec |
| Streaming queue | Owner-local encoded packet queue | Actual bounded staging and lease/ack | No decoding, capture or transmission | Optional streaming package actual 3 tests each VM/WBC/native; generation restart, backpressure, no stale replay or cross-track A/V sync claim |
| Streaming | DASH, fMP4 sample demux/WebM incremental, RTMP/RTSP/WebRTC | Not qualified in this exact source checkpoint | Not qualified in this exact source checkpoint | Dedicated bounded manifest/segment/accounting/cancel/transport work; no DRM or encryption claim |

Historical `wang-mpeg` external Rust command helpers are not Wang-native codec support and are not a hidden fallback. New media paths refuse unsupported codecs explicitly; no user-side FFmpeg executable or system C toolchain is needed by these actual pure Wang source profiles. Do not substitute a container header, metadata probe or OS decoder for a claimed Wang-native codec. Other independent libraries maintain their own exact version/receipt scope.
