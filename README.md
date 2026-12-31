# wang-av

English | [简体中文](README-CN.md)

Audio/video basics for Wang, built on `wang-bytes`.

## Features
- `WavPcm16(samples, sampleRate, channels)` / `ParseWav(hex)`
- `ResampleMono16(samples, fromRate, toRate)`
- `ListBoxes(hex)` / `HasBoxType(hex, typeHex)` (ISO BMFF top-level boxes)
- `MvhdDurationMs(hex)` (`moov/mvhd` v0/v1)
- AAC: `ParseAdts(hex, bytePos)` / `AdtsFrames(hex)` (profile, sample rate, channels, frame length, raw blocks, sample count), `ParseAudioSpecificConfig(hex)` (audio object type, sample rate, channel config), `AacSampleRate(index)`
- H.264: `ParseAnnexB(hex)` (3/4-byte start codes, NAL types/ref-idc), `ParseSps(payload)` (profile/level, dimensions, chroma, frame_mbs_only, VUI timing FPS), `ParsePpsId`, `ParseAvcConfig` (avcC SPS/PPS/NAL length size), `AvccToAnnexB` / `AnnexBToAvcc`, `HasIdrFrame`

Scope: container/PCM and AAC/H.264 bitstream-parameter level (headers, parameter sets, frame/NAL framing, AVCC/Annex B conversion). AAC MDCT/Huffman spectral decoding and H.264 macroblock/pixel decoding are not implemented; use `wang-codec`/platform decoders for sample reconstruction.

## Test
```bash
wang test tests/Av.test.wang
wang test --native tests/Av.test.wang
```

## Resources

- `src/resources/manifest.json`; `src/Resources.wang`: `ManifestJson`, `ValidateManifest`, `DetectFormat(hex)`, `ValidateMedia(hex)`
- `tests/resources/tone.wav.hex`, `clip.mp4.hex` loaded via `io.read_all`; covered by `tests/Resources.test.wang`
- Additional API: `WavSamples16(hex)`, `ResampleList16(samples, fromRate, toRate)`

Current canonical source entry `src/Av.wang`; exact v3 lock ByteCodec e5fda831 and WangJson773cb30a, normal named-source installation. Focused stock0 VM/native each 6/6 on b7c9 primary compiler.

Container bounds: PCM WAV parser requires complete RIFF length, one PCM fmt/data sequence, checked unsigned chunk lengths and required odd-chunk pad, consistent rate/block/frame alignment; malformed buffers return `Ok=false`. Writer rejects invalid channels/rate/sample width/frame alignment. ISO BMFF top-level listing checks complete 32-bit or extended 64-bit size against actual input before narrowing; `HeaderSize` is 8/16 plus UUID user-type bytes, invalid/truncated ranges return an empty list (not partial success). `MvhdDurationMs` honors v0/v1 child header/type and unsigned 64-bit duration, exact division by scale and returns zero for malformed/unrepresentable milliseconds. Tiny high-word and virtual duration tests use header bytes only. Not full media decode.

## AVI RGB24 (development checkpoint)

`Av.EncodeAviRgb24(frames, width, height, fpsNumerator, fpsDenominator, matteRgb, maxOutputBytes)`
accepts a nonempty list of contiguous top-down RGBA8 frames, with an explicit 24-bit RGB matte.
It returns `AviEncoded` with a checked `Ok/Error` and complete binary `Data`.
Classic single-stream RIFF AVI 1.0 stores bottom-up BGR24 with zero row padding and an
`idx1` keyframe index. Frame timestamps are constant rational FPS (for example 30000/1001).
The encoder checks dimensions (1–32767), exact frame lengths, timing, byte rate, and total
output against the caller cap before allocation. It returns empty data on rejection.
It does not write a file, preserve alpha, encode compressed video/audio, or support
OpenDML, VFR, MOV, WebM, or streaming/large-file publication. The caller owns storage.

Example: `Av.EncodeAviRgb24([rgbaFrame], 3, 2, 30000, 1001, 0x204060, 280)`.
Focused 3×2 Wang VM tests (2/2) and generated fixture passed on a pre-release compiler
candidate. The [manual public ARM64 hosted receipt](https://github.com/neko233-com/wang-av/actions/runs/52719885388)
independently parsed and decoded the actual 376-byte Wang-generated AVI: exact RGB pixels,
three frames, timestamps 0/1001/30000/2002/30000 seconds (0, 1001/30000, 2002/30000),
duration 1001/10000 seconds. AVI SHA256 `8af903044ae4ec3c46a51e381e4d89dc117a64e0d0a5e17bdd85efea1da05a90`;
decoded RGB SHA256 `ad7c5f9ac08464821b5fbc29eed002256417067cc38a402040352f4d6390a6f3`.
FFmpeg/ffprobe are test-only independent oracles, not shipped dependencies.
Official Wang 1.0.10 ARM64 archive/checksum/ISA/version acquisition passed, but
its source check failed on the canonical Binary builtin and missing cold typed
ByteCodec Git cache. No old compiler compatibility claim. The generated 7×5 input
were pending at that historical checkpoint. The current v0.6.0 official aggregate includes affected source tests; materialize
exact locked dependencies without updating pins, and verify lock bytes before/after.

## Raw QuickTime MOV export

`Av.EncodeMovArgb32(frames,width,height,fpsNumerator,fpsDenominator,matteRgb,maxOutputBytes)`
accepts exact top-down straight RGBA8 frame buffers, nonzero dimensions,
positive rational constant frame rate, explicit 0xRRGGBB matte and output budget.
Returns MovEncoded Ok/Error/Data and dimensions, frame count/rate. It writes a
genuine self-contained QuickTime raw video sample track with ftyp/moov/mdat,
stsd/stts/stsc/stsz/stco, opaque top-down ARGB32 samples and exact reduced
integer-rational timing, with straight-alpha matte compositing. All lengths,
duration, dimensions and output capacity checked before full output allocation.
No audio, H.264, HEVC, VP8 or other compression/encoding claim. No runtime
external codec, C toolchain or filesystem writes. Requires exact Wang 1.0.11
(`v1.0.11`), declared in `wang-toolchain.toml`; no older fallback.

See [MOV verification](docs/MovVerification.md).


## WebM mux of genuine pre-encoded visible VP8 intra frames

Av.MuxWebmVp8Intra(packets,width,height,fpsNumerator,fpsDenominator,maxOutputBytes,maxClusterBytes)
takes complete actual compressed visible VP8 keyframe packets. Exact frame
envelope and budgets checked before output allocation. Finite EBML Segment,
one video track, no lacing, independently seekable Cluster/Cues per keyframe,
absolute rational-to-nearest-ms timestamps, explicit adjacent durations.
No audio, raw RGBA conversion, VP8 encoder or VP9/AV1/interframe admission.
Caller must supply genuine encoded frames; this is not an entropy validator.
No runtime external codec or system toolchain. See [actual verification](docs/WebmVerification.md).

## VP8 DC-only source checkpoint

`Av.EncodeVp8KeyframeDcYuv420` creates genuine independent visible VP8 version-0 keyframes from bounded 8-bit I420 input; it is deliberately low-detail (DC-only, no AC/inter filtering). See [scope, API, independent verification and provenance](docs/Vp8Dc.md). The original v0.4.0 tag remains pre-encoded VP8 mux only.

## Bounded HLS manifest source stage

`Av.ParseHls` parses strict bounded master/media playlist metadata, exact integer microsecond timing, sequence/discontinuity/byte ranges/map and explicit codec-qualified variant selection. No URI fetch, encryption/DRM, adaptive measurement or complete playback claim. See [HLS scope and verification](docs/Hls.md) and [capability matrix](docs/MediaCapabilities.md). Current development source adds [pure selected snapshot cursor](docs/HlsCursor.md) with one detached metadata lease, sliding range/map/discontinuity identity, bounded retry/deadline, explicit forward restart and ENDLIST ack; affected7×3 actual. No fetching or codec/playback claim.

## VP8 bounded DC+AC source checkpoint

`Av.EncodeVp8KeyframeIntraYuv420` creates genuine visible VP8 keyframes with all sixteen residual coefficients in the bounded current intra profile. Actual independent decoder exact reconstruction for three synthetic quantizers; no inter-frame encoder or native decoder claim. See [scope and evidence](docs/Vp8Ac.md).

## Incremental ISO BMFF framing source stage

`Av.CreateIsoBoxReader` exposes bounded byte-window top-level atom events and exact signed64 offsets; no media payload retention or sample demux claim. See [scope](docs/IsoBmffStream.md).

## Fragmented MP4 sample metadata source stage

`Av.ParseFmp4Fragment` validates a bounded one-track one-run moof/mdat sample plan with signed CTS, checked absolute offsets and exact tick durations. Real independent packet extraction and time comparison; no payload decoding or full demux claim. See [scope and actual evidence](docs/Fmp4Fragment.md).

## Optional independent streaming package

[`streaming/`](streaming/README.md) is a separate Wang 1.0.11 package with locked WangHttp dependency, explicit monotonic clock, bounded nonblocking literal-IPv4 HTTP full/206 range download, backpressure and cancellation. Actual independent native localhost eight cases, no HTTPS/complete HLS playback.

## Bounded MJPEG AVI (development source)

`Av.MuxAviMjpeg` writes genuine baseline JPEG packet streams into classic video-only AVI 1.0 with exact rational rate, bounded output and packet structure admission. No audio or JPEG entropy decoder implied. See [scope and independent decode](docs/MjpegAvi.md).

`Av.MuxAviMjpegPcm16` adds exact caller-provided PCM16LE mono/stereo interleave with rational sample boundaries (no resampling or implicit audio drop); see [scope](docs/MjpegPcmAvi.md).

## 0.5.0 source scope

The root package metadata adds bounded visible DC/DC+AC VP8 keyframes, HLS playlist parsing, ISO BMFF top-level streaming framing, single-run fMP4 sample metadata, MJPEG AVI video-only and optional exact PCM16LE interleave. These are separately scoped implementations, not a general decoder, inter-frame video encoder, complete streaming player or FFmpeg replacement. The optional `streaming/` package retains its independent version 0.1.0; its HTTP/RTMP/queue source does not become a root-package capability by co-location. Previous immutable v0.4.0 remains unchanged.

## Restricted VP8 keyframe decoder (development source)

Actual Wang-native entropy and I420 reconstruction for the existing independent visible B_DC/UV_DC DC+AC profile. Five original packets freshly decoded byte-exact vs independent FFmpeg (developer oracle only); strict malformed/size/profile refusal, no full VP8 decoder or inter/filter/general modes. See [scope](docs/Vp8Decode.md). Immutable v0.5.0 predates this decoder.

## Incremental fMP4 sample payload extraction (development source)

`Av.CreateFmp4SampleDemux` reads a bounded isolated one-moof/one-mdat, single-track/run fragment with fixed sample scratch and one detached pending sample. Exact offsets and native track ticks, explicit Finish/Cancel and incomplete-prefix policy. Actual 10×3 affected tests and independent two-packet byte/timing extraction; no general MP4, codec decoding or complete streaming player. See [scope and evidence](docs/Fmp4SampleDemux.md). Immutable v0.5.0 predates this payload demux.

## Root package 0.6.0 stable

Adds the already independently verified restricted VP8 keyframe decoder and isolated single-run fMP4 sample extraction to 0.5.0. See the precise profile limits above. Actual strict 306/14, 37 tests each Source/WBC/native and independent installed 1×3 passed. [Stable source v0.6.0](https://github.com/neko233-com/wang-av/releases/tag/v0.6.0) exact ce78e394b3b0dacbb9a7a97558ed8ab373c25062; branch runtime was not repeated after tagging. Optional portable and native streaming components retain separate versions and locks. No full VP8/MP4, generic decode, external runtime or broadcast claim.

## Bounded finite WebM sample extraction (development source)

`Av.CreateWebmDemux` extracts one detached sample at a time from the exact finite single-track VP8 layout of the current Wang mux. Cues/offsets, signed relative timestamp and explicit BlockDuration, checked finite element extents, fixed bounded scratch, cancellation and complete Finish. Actual 4×3 affected tests plus independent exact three-packet/timing proof; no laced/inter/unknown-size/general WebM or codec decoder claim. [API and evidence](docs/WebmDemux.md). Immutable AV v0.6.0 predates this development source.

## Finite nested EBML reader (development source)

`Av.CreateEbmlReader` yields bounded header, caller leaf span and explicit master-end events, finite size and canonical IDs, optional shortest-size policy, exact parent/depth/count limits and Finish/Cancel. No payload retention or media/schema claim. Existing finite WebM shares the same VINT authority. Actual affected5×3; [scope and evidence](docs/EbmlReader.md).

## Independent finite WebM VP8 SimpleBlock extraction (development source)

`Av.CreateWebmSimpleVideoReader` uses the generic EBML reader for bounded finite single-track V_VP8 visible keyframes, signed relative PTS and exact TimestampScale, optional track DefaultDuration. Opaque bounded optional index/tag metadata is not a validated seek table. Actual2×3 and independent three packets/PTS from finite external writer. No lacing/inter/unknown-size/other codecs or complete player. [Scope](docs/WebmSimpleVideo.md).

## Explicit tight RGBA8 to I420 bridge (development source)

`Av.Rgba8ToI420Bt601Limited` is bounded even-geometry, straight RGBA8 over explicit RGB matte, deterministic integer limited BT.601 and one 2×2 chroma rounding, detached planar I420. Actual2×3 and seven independent integer reference inputs. No colour management/display/siting claim; VP8 encoder separately requires aligned16. [Scope](docs/I420Color.md).

## Root package 0.7.0 stable

Adds actually qualified finite Wang-profile WebM samples, generic finite nested EBML framing, independent finite VP8 SimpleBlock extraction and explicit RGBA8→I420 BT.601 limited integer conversion. Actual official Wang1.0.11 strict0 (372/19), 46 tests each Source/WBC/native, zero unsupported/skipped. Actual independent installed consumer strict375/20 and1×3 passed. [Stable source v0.7.0](https://github.com/neko233-com/wang-av/releases/tag/v0.7.0) exact3b469b2cbe811442bd36b12976ec3390502b2dfa; branch runtime not repeated after tagging. Optional streaming/native components independently versioned. No full WebM, lacing/live/inter or complete video player/broadcast/colour management claim.

## Explicit tight I420 to opaque RGBA8 inverse (development source)

`Av.I420ToRgba8Bt601Limited` uses a deterministic limited BT.601 integer matrix, nearest 2×2 chroma, clip after conversion (including out-of-nominal source bytes), opaque alpha255 and exact even geometry/input/output bounds. Actual old forward2 + inverse2 each three modes and seven independent reference vectors. No display colour-management, alpha recovery or generic decoder claim. [Scope](docs/I420Inverse.md). Stable AV0.7 predates this inverse source.

## Timed finite WebM restricted VP8 playback (development source)

`Av.CreateWebmVp8Playback` composes the existing finite one-track SimpleBlock reader, restricted VP8 decoder and explicit I420→opaque RGBA8 inverse. Checked caller monotonic ns/first PTS anchor, bounded one pending detached packet, early wait/explicit backpressure and terminal cancel/Finish; exact metadata duration only. Three genuine generated independent admitted keyframes, exact actual independent decoded RGBA/PTS and affected4×3. Original general packet explicitly refused. No full WebM/VP8 player, audio, rendering or display claim. [Scope](docs/WebmPlayback.md).

## Checked finite EBML write primitives (development source)

`Av.FiniteEbmlElementSize`, `WriteFiniteEbmlHeader`, `WriteFiniteEbmlUInt`, `WriteFiniteEbmlBinary` use the sole shared existing WebM writer arithmetic, canonical ID and shortest finite sizes, full caller output extent before mutation, no allocation or I/O. Exact old 1551-byte video-only mux byte identity; affected14×3 all actual. Caller owns exclusive output/disjoint input and element schema; no generic Matroska/audio mux yet. [Scope](docs/EbmlWrite.md).

## Root package 0.8.0 candidate

Cohort: explicit inverse I420→opaque RGBA8, bounded timed finite restricted VP8 WebM playback, checked finite EBML writer shared by old exact byte-identical video-only mux, and read-only `Av.VisibleVp8Envelope` delegating the sole existing visible VP8 packet envelope logic (not entropy validation). This candidate preserves the immutable v0.7.0 release and independent optional streaming/native components. Actual official Wang1.0.11 Mac ARM64 CWANG=0 strict401/21 zero, 53 cases each Source/WBC/native in 19 files, no skips/unsupported; [aggregate receipt](docs/Av080AggregateReceipt.json). Independent exact tagged installed consumer still required before stable release. No audio-track mux, general WebM/VP8 or display/transport claim.

Stable [v0.8.0](https://github.com/neko233-com/wang-av/releases/tag/v0.8.0) exact b7d257da5779e44ad2a18d6fe28a016d4bc820ac: independent official **tag-installed after tag** exact three-generation graph strict405/22 and representative1×3 all passed plus marker. [Reproducible installed scope](examples/installed-v080/README.md). Aggregate53×3 actual as above; previous v0.7.0 and independently versioned streaming/secure tags immutable. No new audio-track mux or generalized playback/codec claim.

## Optional independent finite VP8 + caller-preencoded Opus WebM mux (development)

Separate [avmux package](avmux/README.md) uses exact stable AV0.8 and Audio0.9, no dependency change to root AV. Explicit mapping0 OpusHead, preSkip/final discard and exact audible end equal contiguous video µs, shared checked finite EBML writer and Opus framing. Actual3×3 and independent decoded 40ms video/PCM from same exact 956B finite WebM. No PCM→Opus encoder, general codec/player/seek/broadcast/RTMP audio. Stable [avmux-v0.1.0](https://github.com/neko233-com/wang-av/releases/tag/avmux-v0.1.0), exact 52b9e81a, independent exact tag-installed strict755/42 and1×3 plus marker ([example](avmux/examples/installed-v010/README.md)); root AV0.8 remained Latest at the avmux release.

### Development single-track fragmented MP4 init metadata

[ParseFmp4Init and ExactFmp4DurationUs](docs/Fmp4Init.md) add bounded complete self-contained single-track empty-table init metadata, exact declared timescale and entry identity, checked nonnegative rational duration. Actual affected13×3, independent same real HLS video map→two sample ticks→1s and tiny silent AAC init metadata only. Opaque sample-entry codec bytes; no general moov/decode/DRM, stable AV0.8 unchanged.

### Development sequential same-init HLS fMP4 track clock

[CreateFmp4TrackTimeline](docs/Fmp4TrackTimeline.md) uses sole init and incremental fragment demux, exact selected HLS map/range/sequence/attempt and contiguous same-track DTS==PTS, declared rational duration. PrepareFinish then caller sole cursor Ack and concrete LastAck receipt CommitPrepared; provisional failed prefix discarded, no inferred advancement or atomic cross-owner claim. Actual affected24×3 and independent two real synthetic consecutive opaque fMP4 fragments, second retry, exact2s. No network/codec/reorder/DRM or playback claim. Root AV0.8 remains immutable.

## Root package 0.9.0 candidate

Coherent source version advances only exact bounded selected HLS snapshot cursor, single-track empty fragment init metadata/declared sample-entry identifiers, exact nonnegative duration ticks to µs and sequential same-init fMP4 track clock via explicit PrepareFinish, caller sole Cursor.Ack and concrete receipt CommitPrepared. Prior local HLS map/range/sample extraction proof remains separate optional Streaming0.3 example, no root transport capability. Actual official Wang1.0.11 CWANG=0 Mac ARM64 strict467/24 zero diagnostics, 64 cases each Source/WBC/native across22 files, all192 executions pass with exact prior root lock unchanged. [Aggregate receipt](docs/Av090AggregateReceipt.json). Independent immutable tag-installed representative pending before source release; prior stable AV0.8 and AVMux0.1/streaming/secure tags and dependency pins unchanged. No general HLS/MP4/codec decode, B-frame reordering, atomic cross-owner transaction, DRM, device or external live claim. Developer synthetic independent reference only; no runtime external codec.

Stable [v0.9.0](https://github.com/neko233-com/wang-av/releases/tag/v0.9.0) exact `a2b4a19453da71dc7c1783e871e22db100ddb17a`: actual independent immutable tag-installed after tagging, strict469/25, representative1×3 and marker, exact generated lock and 69 source files across the root package readset verified. [Independent installed example](examples/installed-v090/README.md). Prior stable AV0.8 and optional component tags/pins remain immutable.

## Aligned finite MPEG-2 TS metadata (development after stable AV0.9)

`Av.CreateMpegTsReader` admits a narrow aligned188 packet subset: exact current single-program PAT/PMT sections and CRC, continuity, declared elementary PES lengths and raw PCR/PTS/DTS metadata, one pending scalar receipt, bounded packet scratch and Finish/Cancel. Actual independent 12-packet2256B synthetic syntax fixture, standalone and package affected3×3. No elementary payload assembly, codec, resync, encrypted/changed tables, wrap recovery, general TS/HLS or external runtime claim. [Scope](docs/MpegTs.md). Stable AV0.9 unchanged.

Optional `PendingPesData` / `TakePesData` on the same TS reader detaches one actually admitted declared PES payload span ≤184 bytes and exact within-PES offset, preserving raw packet timing metadata. Mutually exclusive metadata/span Take and terminal cancel, including zero-byte first span; no whole PES/access unit assembly, decoder, timestamp inference or general TS/HLS. Actual prior3+new3 each Source/WBC/native through unchanged root factory; independent seven opaque span fixture. [Scope](docs/MpegTsSpan.md).

### Independent genuine synthetic TS opaque payload proof

Two independently generated tiny 16×16 MPEG2 video frames (no audio) form an actual 1880B/10-packet TS. The initial independent tool auto-probe misidentified the tiny TS as MPEG PS; the single explicit `-f mpegts` developer-only correction used identical bytes. Independent copy yields 539 opaque elementary bytes, two PES259/280 and exact raw PTS180000/225000 DTS135000/180000 at90kHz; four spans157/102/157/123 exact hashes. Wang direct actual1×3 (strict87/4) matches all exact bytes and raw clocks; no Wang MPEG2 decode/encode, universal TS/HLS or runtime FFmpeg. [Receipt](docs/MpegTsRealInteropReceipt.json).

## Root package 0.10.0 candidate

Coherent two new scoped capabilities: strict aligned188 single-program TS metadata and detached declared packet PES payload spans. Actual official Wang1.0.11 Mac ARM64 CWANG=0 strict504/25, 24 files70 cases each Source/WBC/native (210 actual, all pass), unchanged exact root lock. [Aggregate receipt](docs/Av0100AggregateReceipt.json). Independent immutable tag-installed representative still required before source release. Prior stable AV0.9 and independent AVMux/streaming/secure tags/pins unchanged. No codec/general TS/HLS/transport or physical claim.

Stable [v0.10.0](https://github.com/neko233-com/wang-av/releases/tag/v0.10.0) exact `9195647171fc667367d7c1f0432f5816644e8284`: actual independent immutable **tag-installed after tag**, strict508/27, representative1×3 and marker on genuine tiny synthetic TS opaque spans and raw clocks, exact official generated lock and 74 aggregate source files verified. [Independent example](examples/installed-v0100/README.md). Prior AV0.9 and optional source tags/pins remain immutable.

## Selected HLS independent TS segment owner (development after AV0.10)

`Av.CreateHlsTsSegment` binds explicit selected URI/range/epoch/sequence/attempt and actual bounded aligned body extent; new strict TS reader per independent segment, no EXT-X-MAP, one provisional tagged metadata or detached PES span, explicit `PrepareFinish`, sole caller cursor Ack and concrete LastAck `CommitPrepared`. Raw packet timing only, playlist EXTINF clock not media-duration validation; failed prefix discard/exact retry, no cross-segment CC/PTS/codec, transport, ES assembly or cross-owner atomicity. Actual standalone4×3 and package affected14×3 (42), prior stable0.10 unchanged. [Scope](docs/HlsTsSegment.md).

### Strict raw AAC-LC framing (development)

`Av.ParseAacLcConfig` and `Av.NewAacLcAdtsReader` add exact two-byte AAC-LC ASC, indexed 44.1/48 kHz mono/stereo, GA flags0, MPEG-4 no-CRC single-block ADTS and bounded one pending detached opaque access unit. Exact 1024 sample clock; no resync, PCM codec, transport or broadcast. Shared legacy rate/header authority preserves broader hex escaped/explicit ASC and multiblock semantics. Actual standalone4×3 and affected legacy6+strict5 each3; stable AV0.10 unchanged. [Scope and receipts](docs/AacLcFraming.md).

### Strict raw AVC framing (development)

`Av.InspectHighAvcConfig` and `Av.InspectAvcc4AccessUnit` add exact bounded High/level4.1 configuration header declarations, single SPS/PPS, canonical optional High suffix, four-byte NAL lengths, homogeneous IDR/non-IDR VCL, and caller unsigned32 ms/signed24 composition offset. No SPS/slice/picture decode, codec encode or platform broadcast. The broader legacy hex APIs retain previous semantics. Actual standalone 3×3 and affected legacy6+AAC5+AVC3 each three modes; genuine tiny synthetic fixture independently decoded outside Wang only. Stable AV0.10 unchanged. [Scope and receipts](docs/AvcFraming.md).

### Classic AVC/AAC FLV message bodies (development)

`Av.FlvAvcSequenceHeader/Picture/SequenceEnd` and `Av.FlvAacSequenceHeader/Raw` construct detached bounded classic kind9/kind8 bodies via existing strict framing, exact caller video DTS/CTS and cumulative AAC floor clock. No outer tags/file/mux, session/queue/transport, codec or Steam compatibility. Optional genuine AAC external observation was held (empty ASC and differing rounding), with no product widening or decode claim. [Scope and receipts](docs/FlvClassic.md).

## Root package 0.11.0 stable

Official Wang1.0.11 CWANG=0 Apple ARM64 actual aggregate: strict577 functions/29 modules with zero diagnostics, all 29 test files and 87 cases each Source/WBC/native (261; no failures, skips or unsupported). Exact locked dependency resolution unchanged. [Actual aggregate receipt](docs/Av0110AggregateReceipt.json). Four narrow additions over root0.10: selected HLS independent TS body extent/explicit cursor-ACK receipt; strict raw AAC-LC ASC/ADTS opaque access units; strict High4.1 AVC configuration/AVCC4 NAL envelope; detached classic AVC/AAC FLV bodies with checked CTS/native sample-floor clock. No outer FLV mux, RTMP/transport, codec decode/encode, Steam or broadcast acceptance. The optional genuine AAC external observation remains held, not qualification. Stable [v0.11.0](https://github.com/neko233-com/wang-av/releases/tag/v0.11.0) exact `3e80a9b53e60cf8a69da125154f733bb8a2046e4`: independent actual immutable-tag installation after tag, strict586/32 zero, representative1×3 and marker, 92 exact source/test/metadata/lock/reference files and three clean generations verified. Initial cold missing transitive cache and fractional HLS version fixture refusal preserved; one exact correction each, no product/lock change. [Independent installed example](examples/installed-v0110/README.md). Prior AV0.10 and optional component pins remain immutable.


### Finite classic AVC/AAC MP4 clip (development)

`Av.EncodeMp4AvcAac` uses existing strict High4.1 all-IDR AVCC4 and AAC-LC 48k ADTS framing, explicit caller geometry, exact common 48000 tick duration and constant video DTS==PTS. Detached finite output ≤64MiB, no encoder, decoder, reorder, trim/edit, fragmented mux, streaming sink or general codec/Steam claim. Actual affected9×3, independent source/native 2414B and own synthetic developer-only I4201728/PCM10240 byte parity and exact PTS. Legacy MOV unchanged. [Scope and exact receipts](docs/Mp4ClassicMux.md).


## Root AV0.12 stable

Official Wang1.0.11 CWANG=0 Apple ARM64 actual strict587/30 zero, 30 test files and 90 cases each Source/WBC/native (270; no failed/skipped/unsupported), unchanged exact root lock. One narrow addition over root0.11: finite self-contained caller-supplied all-IDR AVC AVCC4 + AAC-LC48k MP4, exact common tick duration and no reorder/trim. Prior independent own synthetic 2414B file/source-native identical/complete developer-only I420 and PCM parity; not runtime codec or general MP4/Steam. [Aggregate receipt](docs/Av0120AggregateReceipt.json). Stable [v0.12.0](https://github.com/neko233-com/wang-av/releases/tag/v0.12.0) exact `86b5a8c6a21f07311cf01b2c6931386cd70cdb9c`: independent canonical v3 tag-installed actual strict595/33 zero, representative1×3 and marker, exact97 files and three clean generations. Earlier plain get refusal and incorrect legacy v2 acquisition explicitly held; canonical fresh exact tag acquisition only. [Installed example](examples/installed-v0120/README.md). Prior root0.11, optional Streaming/Secure and AVMux tags unchanged.


### Explicit caller-declared MP4 priming/remainder (development)

`Av.CreateMp4TrimOptions` and `Av.EncodeMp4AvcAacTrimmed` opt into exactly 1024 AAC priming samples and tail0..1023, exact audible/video duration, single audio unit-rate edit and final stts delta only if instructed. Old no-trim exact bytes unchanged. Own same-source 30/32 frame diagnostic actual source/native3281/3351 and complete independent developer-only decoded I420/PCM identical to reference, flash15/onset24000/peak24001; old immutable0.12 no-output mismatch preserved. Affected12×3. No universal delay/gapless, runtime codec, device or Steam. [Scope and receipts](docs/Mp4Trim.md).


## Root AV0.13 stable

Official Wang1.0.11 CWANG=0 Apple ARM64 actual strict591/30 zero, 31 test files and 93 cases each Source/WBC/native (279; no failed/skipped/unsupported), unchanged exact root lock. One narrow addition over root0.12: explicit caller AAC 1024 priming and 0..1023 tail, finite MP4 single audio edit and declared final stts duration, exact audible/video equality. Prior own same-source external diagnostic actual 30/32 frames, two exact3281/3351B source/native and independent complete decoded I420/PCM reference and event/time parity, old no-trim exact unchanged; no universal priming/gapless/general codec/Steam. [Aggregate receipt](docs/Av0130AggregateReceipt.json). Stable [v0.13.0](https://github.com/neko233-com/wang-av/releases/tag/v0.13.0) exact `2a78ec65a96edbffe20f1e4563595e44f9be6944`: independent canonical v3 first-attempt exact tag-installed actual strict599/32 zero, representative1×3 and marker, 101 exact files/three clean generations. [Installed example](examples/installed-v0130/README.md). Prior root0.12, optional AVMux/Streaming/Secure tags unchanged.

### Exact finite classic MP4 writer-profile inspection

`Av.InspectClassicMp4` recovers detached config and bounded scalar sample offsets/lengths/48k clocks only for the existing exact finite no-trim/explicit trim writer profile; caller retains unchanged input. Strict one chunk per track/exact contiguous mdat and existing IDR/ASC framing, unknown/general MP4 refused. Prior affected16×3 plus corrected direct facade3×3 actual; initial root ownership refusal retained, writer/decoder unchanged. [Scope and receipts](docs/Mp4ClassicInspect.md).

## Root AV0.14 stable

Official Wang1.0.11 CWANG=0 Apple ARM64 strict608/32 zero, exact 32 test files/96 cases each Source/WBC/native (288 actual first run); unchanged verified root dependency lock. Adds only exact finite classic writer-profile MP4 inspection, detached AVC config/ASC and bounded scalar per-sample offsets/lengths/48k media and presentation clocks, same sole AVC/ASC checks and complete single-chunk-per-track contiguous mdat. Prior 2414/3281/3351 own diagnostic files matched every independent sample row/payload SHA; general external MP4 refused, no raw media retention or general decoder. Affected16×3 then corrected direct facade3×3, initial ownership refusal preserved, writer/decoder unchanged. [Aggregate receipt](docs/Av0140AggregateReceipt.json). Stable [v0.14.0](https://github.com/neko233-com/wang-av/releases/tag/v0.14.0) exact `0b0f2676575aa2a7f0dd9ba2adfd247a2aa75f8a`: independent canonical v3 first-attempt immutable tag installed strict626/34 zero, representative1×3 and marker, 107 exact files/three clean generations. [Installed example](examples/installed-v0140/README.md). Prior root and optional component tags unchanged.


### Explicit packed PCM24LE AVI audio (development)

`Av.MuxAviMjpegPcm24Extensible` shares the existing finite AVI writer with exact unchanged PCM16, adds explicit packed signed mono/stereo PCM24LE 8–192k in WAVEFORMATEXTENSIBLE with valid24 and exact mono/stereo mask. Actual Linux 11×3 and independent full RIFF/PCM+RGB decoder parity on own synthetic 96k odd chunk and 192k stereo, no runtime codec, device, source precision inference or live transport. [Scope and exact receipts](docs/MjpegPcm24Avi.md). Root0.14 stable remains unchanged.
