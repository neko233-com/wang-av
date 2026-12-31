---
name: wang-av
description: "Inspect Wang audio/video container metadata, PCM samples and simple transport bitstreams."
---

<!-- wang-library-agent-skill:v1 -->
# wang-av

Use the exact package API, not a guessed standard-library equivalent.

- Package: `wang-av`, manifest version `0.10.0` (stable), entry `src/Av.wang`.
- Stable source revision: `9195647171fc667367d7c1f0432f5816644e8284` (`v0.10.0`), exact independently tag-installed actual. Previous v0.9.0 and earlier tags immutable.
- Catalog source evidence: `not catalogued (not a runtime proof)` (historical proof may differ from the source revision).
- Declared dependency aliases: ByteCodec, WangJson. Preserve a checked lock and the configured shared cache.
- Read `wang.toml`, `src/Av.wang`, and `README.md` before implementing a consumer; exact signatures and limitations live there. Relative imports are case-sensitive.
- For a new consumer, the named-ref descriptor is `Av = { git = "https://github.com/neko233-com/wang-av", branch = "main" }` under `[dependencies]`. Verify the resolved commit against the source you reviewed and retain its exact lock. Import with `import Av;`. Do not silently update an existing lock.

## Choose the API

`WavPcm16`, `ParseWav`, `ResampleMono16`, `ListBoxes`, `ParseAdts`

- Use explicit PCM rate/channels and checked result fields; inspect ISO BMFF boxes or ADTS headers for supported metadata.

## Boundaries

- Not a full decoder/transcoder or streaming multimedia framework; avoid large media fixtures and untrusted file size allocation.

## Local validation

- Start with `wang check .`; run only the affected existing test group(s): `tests/Av.test.wang`, `tests/Resources.test.wang`.
- Example from repo root: `wang test tests/Av.test.wang --strict -j 1` and `wang test tests/Av.test.wang --strict --native -j 1`. These are commands, not new verification receipts. Use only the changed test group during development; use explicit synthetic/local service fixtures and remove only owned scratch processes/files.
- If the checked compiler or dependency rejects older syntax, migrate intentionally with tests; never disable ownership to hide a diagnostic. Do not claim TLS, live service, platform or production acceptance beyond actual evidence.

Canonical current exact v3 lock: ByteCodec `e5fda831df8bcdfb8f518cdf58fb2223ad042fce`, WangJson `773cb30ac82968053c8108b3193bffce6f522b84`. Keep distribution origins and current Pascal aliases; normal exact install only. No native codec/system OCR dependency.

Parse RIFF/ISO BMFF only after complete checked buffer ranges; no partial box success after malformed tail, `HeaderSize` carries actual 8/16/UUID header. Virtual 64-bit mvhd arithmetic uses exact limbs; no large media fixture needed. Current affected stock0 VM/native8/8 on b7c9, new strict19f26890 root ownership0.

## Bounded AVI RGB24

- `EncodeAviRgb24`: explicit contiguous top-down RGBA8 frames, width/height, exact positive rational FPS, RGB matte, caller maximum output bytes. Check `Ok` before consuming `Data`; on failure data is empty. No implicit file writes or alpha retention.
- One classic RIFF AVI 1.0 BGR24 video stream, bottom-up/padded rows and idx1; no codec/audio/OpenDML/VFR/MOV/WebM/streaming claim.
- Affected source tests: `tests/Avi.test.wang`. Independently verify actual generated tiny 3×2 and 7×5 fixtures on manual standard public ARM64 workflow `avi-interop.yml`; FFmpeg is oracle-only. Actual 3×2 candidate VM 2/2 and independent hosted RGB decode passed ([receipt](https://github.com/neko233-com/wang-av/actions/runs/52719885388)); official 1.0.10 rejects canonical Binary and lacks cold typed ByteCodec cache. At that historical checkpoint, 7×5 actual generation and official compiler proof were pending; current v0.6.0 official aggregate includes the affected source tests. Materialize exact locked dependencies without update and verify lock bytes before/after. Prefer hosted verification, no routine local heavy tests.

- `Av.EncodeMovArgb32(frames,width,height,fpsNumerator,fpsDenominator,matteRgb,maxOutputBytes)` produces a genuine raw ARGB32 QuickTime video-only track with exact rational timing, top-down frames, and explicit straight-alpha matte composition. Budget and exact frame lengths checked before output; no audio/compressed video claim, no external codec runtime. See `src/Mov.wang`, `docs/MovVerification.md`; keep AVI and dependency pins unchanged.


- Av.MuxWebmVp8Intra admits complete visible intra-only VP8 packets, not raw RGBA/IVF headers or arbitrary interframes. Finite EBML/SeekHead/Cues, bounded Cluster and total output, nearest absolute millisecond timing. No entropy-validation or encoder claim. Use exact Wang1.0.11 and tiny actual independently decoded fixture, see docs/WebmVerification.md; FFmpeg only a pinned maintainer oracle.

## VP8 bounded native source checkpoint

- `Av.EncodeVp8KeyframeDcYuv420`: exact I420 dimensions multiple of16, q0..63, explicit pixel/packet caps, check Ok before Data; genuine low-detail visible keyframe only, no AC/inter/loop filter/alpha or full encoder claim.
- Exact direct source strict0 and 2/2 VM/WBC/native, two original 32×32 synthetic frames independently decoded byte-exact through IVF and actual Wang WebM. Read `docs/Vp8Dc.md`, `tests/Vp8Dc.test.wang`; FFmpeg only independent developer oracle, never a runtime call or fallback.
- v0.4.0 immutable tag predates this additive development source. Keep the exact v3 lock and original source/table license provenance.

## Bounded HLS metadata

- `Av.ParseHls(raw,maxBytes,maxSegments,maxVariants)` exact RFC8216 bounded subset. Always check `Ok/Error`; no partial result. Use `SegmentAt`/`VariantAt` checked views, exact timing/sequence/range fields; `ChooseVariantForCodecs` needs explicit supported IDs. No implicit URI fetch, encryption, DRM or unknown tags.
- Pure development cursor: `Av.CreateHlsCursorConfig` and `Av.CreateHlsCursor` use sole existing parser, explicit selected identity, epoch/sequence/attempt, monotonic deadline, immutable range/map and discontinuity descriptor, exact final ack and forward restart. No network or payload authority. `tests/HlsCursor.test.wang` actual4×3 + prior3×3, see `docs/HlsCursor.md`.
- `tests/Hls.test.wang` exact synthetic strict3×3 source proof and malformed limits. Read `docs/Hls.md`; network transport, incremental segments and real decoder activation require separate verified boundaries.

- `EncodeVp8KeyframeIntraYuv420` is the actual bounded DC+AC I420 keyframe source stage; retain the separate DC-only API. No VP8 decoder or inter-frame codec claim. Refer to docs/Vp8Ac.md and use independent FFmpeg only as a developer test oracle, never runtime.

- `CreateIsoBoxReader` streams exact bounded top-level ISO BMFF headers and caller-byte spans, no complete payload buffering or sample demux. Explicit Finish/Cancel; do not infer codec or sample timing from a box type alone.

- `ParseFmp4Fragment` checks only actual framed contiguous one-moof/one-mdat single-track sample metadata; require exact framing custody, no implicit trex/init/default offset or encrypted/general demux. Track tick values stay exact without invented seconds. Independent FFmpeg only developer synthetic oracle.

- Optional `streaming/` package has its own exact WangHttp lock and explicit nonblocking SegmentFetch; literal IPv4 HTTP only, caller clock, backpressure/cancel, no hidden HTTPS, retries, complete HLS or codec inference. Use its own package skill and actual localhost fixture.

## Bounded MJPEG AVI

`Av.MuxAviMjpeg` accepts actual complete baseline JPEG packets and emits classic video-only MJPG/00dc AVI with exact rational rate and idx1. Do not claim JPEG entropy validation, audio, general AVI demux, or external runtime converters. Use exact maxOutputBytes and preserve all malformed/budget controls.

`MuxAviMjpegPcm16` requires exact floor of rational duration as PCM16LE sample frame count, no padding/resample/Q31 conversion. Reject any unsupported audio policy rather than implicitly dropping samples.

## Restricted VP8 decode (development source)

`Av.DecodeVp8KeyframeIntraYuv420` performs actual bounded entropy/inverse reconstruction only for the supported independent visible B_DC/UV_DC profile. Preserve exact header/partition/token/size refusals and affected encoder regressions; no arbitrary VP8, inter/filter/other predictors or external runtime decoder. See exact receipt.

## Incremental fMP4 samples (development)

`Av.CreateFmp4SampleDemux`: isolated ordinary moof then finite mdat, exact single-run sample metadata, fixed sample scratch, one detached sample; honor consumed input, pending Take, exact Finish and Cancel. Do not infer general MP4, codec or complete fragment from prefix. See docs/Fmp4SampleDemux.md and actual affected 10×3 evidence.

Root 0.6.0 stable includes restricted VP8 keyframe decode and isolated single-run fMP4 incremental sample extraction; actual aggregate 37×3 and independent installed 1×3 passed on exact tagged source. Optional streaming components remain independent.

`Av.CreateWebmDemux`: exact finite Wang single-track VP8 mux profile only; one detached Take, bounded Cues/sample scratch, signed relative timestamp/explicit duration and exact Finish. Reject lacing/unknown sizes/inter/other codecs; shared envelope check is not entropy validation. Actual affected 4×3 and developer-only independent packet/time proof; see docs/WebmDemux.md.

`Av.CreateEbmlReader` framing only: canonical ID, finite VINT (optionally shortest), explicit EnterMaster from current header, caller-owned leaf span, drain zero-consume master close before Finish. No retained payload, schema inference or unknown-size/lacing/codec claim. Actual affected5×3; docs/EbmlReader.md.

`Av.CreateWebmSimpleVideoReader`: first independent finite one-track V_VP8 keyframe SimpleBlock profile, signed relative PTS, exact scale and optional DefaultDurationNs separate, one detached sample. Recognized optional seek/tag/cue data opaque bounded, not validated seek. Actual2×3 + three independent packets and timing; no lacing/inter/unknown-size/audio/codec claim. docs/WebmSimpleVideo.md.

`Av.Rgba8ToI420Bt601Limited` exact tight even RGBA8, explicit matte, integer limited-range YUV and one-round 2×2 chroma, independent detached planes. VP8 requires aligned16 separately; no display/siting/full colour management or codec claim. Actual2×3 plus seven independent reference fixtures; docs/I420Color.md.

Root 0.7.0 stable adds four scoped actual capability labels; official Wang1.0.11 aggregate46×3, strict372/19. Independent installed strict375/20, 1×3 and marker verified on exact tag source before tagging. Preserve exact v3 lock and separate streaming versions.

`Av.I420ToRgba8Bt601Limited` (development source after AV0.7): exact tight even I420, explicit limited BT.601 integer nearest 2×2 chroma, no input preclamp, final RGB clip and opaque alpha255, bounds before allocation. Old forward2+new inverse2 actual each modes; seven independent integer vectors. No alpha recovery/display/chroma siting or codec claim; docs/I420Inverse.md.

`Av.CreateWebmVp8Playback` development source after AV0.7: finite SimpleBlock→restricted intra VP8→explicit inverse RGBA, caller monotonic ns and checked first PTS anchor, one pending packet and early wait/Consume0 backpressure, exact Finish/cancel. Three genuine Wang synthetic keyframes actual independent reference and affected4×3; original general VP8 payload explicitly refuses. No renderer/audio/transport/full WebM/VP8 claim. docs/WebmPlayback.md.

`Av.FiniteEbmlElementSize`, `WriteFiniteEbmlHeader`, `WriteFiniteEbmlUInt`, `WriteFiniteEbmlBinary` development after AV0.7: sole checked canonical finite EBML writer, virtual size no allocation, full extent before any mutation, caller exclusive output and separate borrowed input/schema. Old exact video-only mux1551 bytes unchanged, affected14×3 actual. No generic Matroska/audio track mux or live unknown-size claim. docs/EbmlWrite.md.

Root 0.8.0 candidate actual strict401/21, 53 cases each Source/WBC/native across19 files; no skips/unsupported. Independent exact tagged install actual strict405/22 and1×3 plus marker; `VisibleVp8Envelope` only delegates existing visible packet envelope, not entropy. docs/Av080AggregateReceipt.json.

- Development fMP4 initialization: ParseFmp4Init and ExactFmp4DurationUs use bounded complete one-track self-contained empty-table profile, explicit opaque sample-entry ID/declared geometry and exact nonnegative tick duration (no rounding). Actual affected13×3 and real synthetic video1s/AAC init metadata-only developer oracle. Do not infer codec support, general moov/DRM or use implicit trex defaults. See docs/Fmp4Init.md.

- Development sequential Fmp4TrackTimeline: same parsed init/rendition/epoch and exact HLS byte-range lease, contiguous DTS==PTS and exact declared duration. PrepareFinish, caller sole cursor Ack, then verify concrete LastAck in CommitPrepared before committing track clocks. Never interleave another cursor action after Ack until CommitPrepared; discard failed provisional prefix, retry with exact next attempt. No cross-owner transaction, no network/codec/reorder/DRM. Actual24×3 and independent real two-fragment synthetic2s with second retry. See docs/Fmp4TrackTimeline.md.

Root0.9 candidate exact official strict467/24, actual64×3/22 files with unchanged lock and no skip/unsupported. Four precise new capabilities: selected HLS snapshot cursor, finite empty-table single-track fMP4 init metadata, exact nonnegative duration µs, sequential same-init DTS==PTS track clock with explicit caller sole Ack and actual LastAck receipt commit. Independent immutable tag-installed consumer pending source release; prior stable AV0.8 and optional tags/pins unchanged. See docs/Av090AggregateReceipt.json. No runtime external, general codec/transport/DRM or cross-owner atomic claim.

Root0.9 stable exact tag independent actual strict469/25, representative1×3 + marker (examples/installed-v090/README.md). Prior AV0.8 and optional graph pins remain immutable.

- Development after stable AV0.9: `Av.CreateMpegTsReader` aligned188 strict one-current-program PAT/PMT CRC, declared PES finite/unbounded metadata and raw PCR/PTS/DTS, bounded one-packet scalar receipt. Use explicit Take then Finish/Cancel; never infer ES payload/codec/general HLS/TS/clock recovery. Actual independent tiny2256B fixture and standalone/package affected3×3. docs/MpegTs.md.

- Optional `PendingPesData` / `TakePesData` on same TS reader: detached actual declared PES payload per packet ≤184B, exact within-PES offset, raw PCR/PTS/DTS; mutually exclusive metadata Take, no assembly or inferred timestamp. Actual old3+new3 each modes, unchanged factory/lock, independent seven opaque spans incl zero start. docs/MpegTsSpan.md.

Root0.10 candidate exact actual strict504/25,70×3/24 files and unchanged root lock. Two narrow TS metadata/span capabilities. Independent genuine synthetic TS direct1×3 exact four opaque spans/539B and raw clocks, developer FFmpeg only (initial auto-probe refused, exact bytes explicit format accepted). Independent immutable tag-installed representative pending, stable0.9 and optional tags/pins unchanged. docs/Av0100AggregateReceipt.json and docs/MpegTsRealInteropReceipt.json.

Root0.10 stable exact immutable tag independent actual strict508/27 and representative1×3+marker, 74 exact product files and official lock; genuine tiny synthetic TS opaque spans/raw clocks (examples/installed-v0100/README.md), no codec/runtime FFmpeg/transport claim. Prior optional graph pins unchanged.

- Development after AV0.10: `Av.CreateHlsTsSegment` exact selected HLS lease/explicit body length, map refusal, fresh sole aligned188 TS reader each independent segment/attempt. Provisional metadata or detached ≤184 PES span, exact Finish then caller sole Ack and concrete LastAck commit. EXTINF playlist position only; no media-duration/CC/PTS continuity/codec/transport/ES assembly, no cross-owner atomic promise. Actual standalone4×3/package14×3. docs/HlsTsSegment.md.

- Development strict raw AAC-LC: `Av.ParseAacLcConfig` exact ASC2 AOT2, indexed44.1/48k mono/stereo GA flags0; `Av.NewAacLcAdtsReader` bounded MPEG4/noCRC/single raw block matching declared config, one pending detached opaque AU ≤8184B and exact 1024 sample clock. Legacy hex APIs remain broader via sole shared scalar authority. Actual standalone4×3 and package legacy6+strict5 each3. No PCM codec, CRC validation, resync, transport, broadcast or Steam claim. docs/AacLcFraming.md.

## Strict raw AVC framing (development after AV0.10)

- `Av.InspectHighAvcConfig(raw,maxConfigBytes)`: exact version1 High100/level41 declaration, one SPS/PPS header and checked extents, four-byte length size, optional canonical 8-bit 4:2:0 suffix with no SPS extension. No SPS/PPS content or association validation. Absent suffix does not certify bit depth/chroma.
- `Av.InspectAvcc4AccessUnit(raw,dts,pts,maxBytes,maxNals)`: strict 16MiB/256 NAL upper bounds, exact positive lengths/end, homogeneous type1 or type5 VCL with explicit optional SEI/AUD/filler, signed24 composition difference from declared u32 millisecond clocks. No entropy/slice decode, picture completeness, CBR/GOP/Steam acceptance or transport/broadcast.
- Original hex APIs remain broader/prefix-permissive; retain shared scalar NAL/length authority. Actual official standalone3×3 and affected legacy6+Aac5+Avc3 each Source/WBC/native, zero strict diagnostics. Developer-only synthetic High4.1 fixture and independent decode parity: `docs/AvcFraming.md`; no external runtime.

## Classic AVC/AAC FLV bodies (development)

- Use the single `FlvClassic` owner via the root AV facade. Body-only kind9 legacy AVC sequence/picture/end, exact strict AVC record/AVCC and caller u32 DTS/signed24 CTS. Body-only kind8 canonical AAC AF00 strict ASC and AF01 opaque typed AAC-LC carrier, cumulative sample-floor milliseconds anchored at zero.
- Whole caller body cap ≤0xffffff, detached body, empty on failure. Typed metadata checks do not establish provenance or actual codec syntax. No outer tags/file/mux ordering, queue, RTMP/session/transport, PCM/video decode, Steam or broadcast.
- Existing synthetic independent AVC-body and opaque AAC vectors; held optional external AAC observation is not qualification and must not broaden strict ASC/clock admission. See `docs/FlvClassic.md`.

Root AV0.11 stable actual aggregate official Wang1.0.11 Apple ARM64 CWANG=0 strict577/29 zero, 29 files87 each Source/WBC/native (261). Four narrow HLS TS/strict AAC/strict AVC/classic body labels only, lock unchanged. Stable exact v0.11.0 source3e80a9b, independent actual after immutable tag installed strict586/32 and1×3+marker; clean 3 generations and92 exact files, one cold transitive seed correction and one fixture-only HLS version declaration correction retained. No outer mux/transport/encoder/decoder/Steam or broadcast.

## Classic explicit opaque RTMP Publisher (development)

Use `Streaming.CreateRtmpClassicPublisher(endpoint,app,streamName,audioRate)` only for explicit caller-declared 44100/48000 classic mode. Pure serial kind9 AVC config then kind8 AAC config at zero, both before media, cumulative native sample-floor AAC clock, checked caller DTS/signed24 CTS and global nondecreasing clock; end only after both tracks. One shared lease/Ack/window and epoch cancel, no direct RTMP wire bypass. Existing unnegotiated constructor remains disabled even if peer sends unsolicited VP8. No AVC/AAC syntax parsing or root dependency; native receiver pending, no TLS/codec/Steam/external broadcast. Actual affected15×3 strict472/14. See streaming/docs/RtmpClassic.md.


## Finite classic AVC/AAC MP4 (development)

Use `Av.EncodeMp4AvcAac` for the explicit finite all-IDR AVCC4 + common AAC-LC48k no-CRC ADTS profile only. Caller geometry is declarative, exact duration equality in common 48k ticks, constant DTS==PTS, no trim/edit, ctts, reordering, fragmentation, runtime codec, streaming sink or general/Steam claim. Actual affected9×3 and independent own synthetic 2414B/source-native exact, developer-only full I420/PCM parity and exact PTS. See docs/Mp4ClassicMux.md. Old MOV and prior stable0.11 unchanged.


Root AV0.12 stable: strict587/30 zero, 30 files90 each Source/WBC/native (270), exact old lock. Adds only finite self-contained all-IDR AVC/AAC-LC48k MP4 with exact common tick duration, no reordered/trimmed samples or generic/runtime codec. Prior developer-only synthetic exact 2414B parity retained; independent exact v0.12.0 source86b5a8c canonical v3 tag-installed strict595/33 and representative1×3+marker, 97 exact files/three clean generations. Prior plain get refusal and legacy v2 explicitly unqualified; no decoder repeat. See docs/Av0120AggregateReceipt.json.


## Explicit finite MP4 audio trim (development)

Use inferred `Av.CreateMp4TrimOptions(...,1024,tail)` (tail0..1023) then sole `Av.EncodeMp4AvcAacTrimmed`. Caller explicitly declares this profile; never infer delay/trim or content provenance. Exact coded−priming−tail=video; audio one rate1 edit and only explicit final stts delta. Old no-trim exact 2414 unchanged. Actual affected12×3; same-source developer-only complete reference decode/time/flash/transient parity 30/32, separate immutable AV0.12 direct no-output mismatch. See docs/Mp4Trim.md. No universal gapless/encoder/decoder/runtime external/device/Steam.


Root AV0.13 stable: strict591/30 zero,31 files93 each Source/WBC/native (279), exact old lock. Adds only explicit caller AAC priming1024/tail0..1023 finite single audio edit/final stts and exact audible/video duration; no universal gapless/runtime codec. Prior own same-source full decoded reference and exact event/time actual retained, old no-trim unchanged. Independent exact v0.13.0 canonical first-run tag installed strict599/32 plus representative1×3/marker,101 files and three clean generations; no decoder repeat. See docs/Av0130AggregateReceipt.json.

Use `Av.InspectClassicMp4(raw,maxBytes,maxSamples,maxSampleBytes)` only for the exact existing finite classic MP4 writer no-trim/explicit trim profile. Inferred plan has detached avcC/ASC and scalar `SampleAt(1|2,index)` offset/extent/48k media/presentation/duration, no retained input, general importer, encoding/decoding or ADTS. Keep original input unchanged; one exact self-contained chunk each and contiguous mdat, sole existing IDR/ASC validators. Actual affected16×3 and corrected root facade3×3, initial borrowed append refusal retained. Prior writer/decoder not rerun; see docs/Mp4ClassicInspect.md.

Root AV0.14 stable: strict608/32 zero,32 files96 each Source/WBC/native (288), exact unchanged root lock. One addition only finite existing classic writer-profile sample metadata inspection, no generic importer/decoder/full media retention. Prior independent actual row+payload SHA evidence and initial owner refusal retained; root facade corrected3×3, independent canonical v3 first-attempt immutable tag installed strict626/34 zero, representative1×3/marker and107 files/three clean generations. No decoder repeat. See docs/Av0140AggregateReceipt.json.


`Av.MuxAviMjpegPcm24Extensible` explicitly selects packed signed PCM24LE mono/stereo 8–192k, WAVEFORMATEXTENSIBLE PCM subtype/valid24 and fixed mono FC or stereo FL|FR mask. Same existing finite AVI owner/rational boundaries and exact RIFF odd padding, previous16 byte-identical. Caller must supply full exact sample frames and genuine admitted JPEG; no Q31 conversion/resampling/inferred bit depth, driver, recording device, decoder or live network. Actual affected11×3 Linux and exact independent developer decode own96k/192k fixture; see docs/MjpegPcm24Avi.md.
