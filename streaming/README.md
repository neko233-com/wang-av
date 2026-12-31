# wang-av-streaming (independent source package)

This optional package uses `wang-http` exact v3 source lock, and is separate from the Wang AV codec/container package. Toolchain Wang 1.0.11, no historical compatibility mode or external media runtime. It is a **bounded HTTP segment transport**, not a complete HLS player, TLS client, DRM or codec.

`PrepareSegment(baseUrl,reference,allowedEndpoint,rangeStart,rangeLength,maxBodyBytes)` validates the literal IPv4 HTTP endpoint and safe same-origin reference before building bytes. Full body: `rangeStart=-1`, `rangeLength=0`; bounded range: nonnegative offset and positive length. No redirect, URL userinfo, fragment, encoded traversal, compression, chunked response, or cross-origin fallback. `ValidateFixedResponse` accepts exact 200/Content-Length or 206/Content-Range and rejects malformed headers before yielding body data. It uses the existing strict WangHttp wire parser and request writer.

`CreateSegmentFetch(..., timeoutMs, chunkBytes)` only prepares local state; caller owns `Start(nowMs)`, `Step(nowMs)`, `Take(nowMs)` and `Cancel()`. Ticks must come from one monotonic clock, nonnegative and nondecreasing. Absolute deadline overflow and clock regression refuse before network progress, retiring an owned socket. `Connected()` is read-only: successful `Step` transition from pending connect makes it true before the next request send. `Step` gives 0 pending, 1 one chunk pending, 2 complete, −1 failed; `Take` detaches a bounded current chunk and reports absolute within-response offset and finality. No implicit network request while a pending chunk awaits `Take`. Fixed 64 KiB header scratch and caller bounded ≤64 KiB body scratch independent of declared body size. No automatic retry or replay; caller must explicitly `Cancel` on abandonment. The final exact body closes rather than reusing connection; surplus bytes in the same read are refused, later bytes arriving after final close are not observed. Previously delivered chunks cannot be revoked after later truncation.

The independent localhost developer fixture is `examples/transport-loopback/Main.wang`; build a private same-package manifest copy changing only `entry` to that path, retain the exact `wang.lock`. `verify-loopback.py ABSOLUTE_BUILT_CONSUMER` uses a bounded synthetic localhost peer and never sends WAN requests. This fixture tests transport only; the separate [installed Git–Git HLS example](examples/hls-installed/README.md) actually qualifies bounded playlist-to-segment composition.

中文：独立有界纯 Wang HTTP 媒体分片传输。显式单调毫秒时钟、非阻塞连接/读写、定长或精确范围响应、分块背压/取消；无运行时转码工具或自动重试。当前不支持 HTTPS、完整 HLS 播放、DRM、加密或编解码器。

## Actual scoped evidence

Official Wang 1.0.11 Mac ARM64 (SHA256 `da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`), CWANG=0: exact WangHttp v3 lock, strict0, four focused tests each VM/WBC/native. Actual native derived fixture and independent localhost peer passed all eight modes: full, range, wrong range refused before body, truncated, cancel, deadline, connected clock regression and Take-only deadline. Last two require Connect then no request bytes and peer accepted EOF. See `docs/LoopbackReceipt.json`; no WAN, TLS, complete playlist playback, physical device or throughput proof.

## Encoded live packet queue

Independent owner-local fixed byte/descriptor ring with explicit generation and keyframe restart, bounded backpressure and one detached lease. See [LiveQueue](docs/LiveQueue.md). No network broadcast or cross-track A/V synchronization.

## RTMP wire primitives

Independent bounded simple handshake and complete serial message framing; real localhost synthetic peer, no AMF publish/TLS/socket lifecycle or complete RTMP client yet. See [scope](docs/RtmpFraming.md).

## RTMP publish-command and negotiated VP8 proof

Bounded simple RTMP serial command phase with exact AMF0 transactions, selected control messages, explicit hard window/ACK and ping, owner generation and send lease. Actual independent native localhost synthetic peer accepted one negotiated VP8 packet and rejected encode-only server capability before media. See [scope and evidence](docs/RtmpPublish.md). No generic server/RTMPS, external broadcast, actual screen capture or integrated live sink.

Exact installed distinct root+component source replay: [synthetic local VP8 publish](examples/installed-vp8-publish/README.md), independent current component `streaming-v0.1.0`; grouped same-origin distinct-ref install on Wang1.0.11 refuses and separate official acquisition generated the actual lock.

## Independent native secure transport (development)

[wang-av-secure](secure/README.md) is a separate native-only package. Its stock TLS1.3 pipe is not imported by this portable Streaming entry, so the existing pure Source/WBC/native protocol graph remains independent. Stable native-only source tag secure-v0.1.0 exact f30ef983 has ten local cases plus independent installed local consumer. New pure [HTTPS request preparation](docs/HttpsPrepare.md) qualifies wire-only Source/WBC/native; actual native fixed-length HTTPS is separate [secure-v0.2.0](secure/examples/https-loopback/README.md), exact0b2539d. Separate stable [native RTMPS secure-v0.3.0](https://github.com/neko233-com/wang-av/releases/tag/secure-v0.3.0) actual local verified VP8 cases, not this portable source or external broadcast.

## Portable streaming0.2.0 stable source component

Pure [RTMP VP8 media accounting](docs/RtmpMediaAccounting.md) uses the same
command/control lease, checked hard window and peer acknowledgement counters.
Pure [HTTPS request preparation](docs/HttpsPrepare.md) is independent of
native TLS. Actual full portable aggregate20×Source/WBC/native and independent installed
consumer1×each at exact source28cd890, now immutable streaming-v0.2.0.
See [exact installed proof](examples/installed-v020/README.md); no post-tag
runtime repeat. streaming-v0.1.0 remains immutable.
No native RTMPS or external broadcast qualification is implied.

## Portable streaming0.3.0 stable

[Named LiveQueueHandle/LiveLease](docs/LiveQueueHandle.md) provides an external typed owner around the sole existing bounded queue, same detached lease fields and explicit pressure/epoch/Ack semantics. Actual full portable strict467/14 and 21×3, zero unsupported/skipped. Independent installed strict475/15 and1×3 passed; [stable streaming-v0.3.0](https://github.com/neko233-com/wang-av/releases/tag/streaming-v0.3.0) exact da79c4bdcea3ed22999e594fc2a26e563e0700cd, runtime executed on same branch source before tag; no posttag repeat. Existing native secure-v0.3.0 remains exact pinned portable0.2, no runtime repin or external transport claim.

## Portable streaming0.4.0 stable

`CreateRtmpClassicPublisher(endpoint,app,streamName,audioRate)` uses the single existing pure Publisher and shared bounded wire/lease/Ack/window. Exact dual opaque AVC/AAC config prefix order, declared cumulative AAC sample-floor clock (44100/48000), video DTS/CTS range, global serial clocks, explicit end after both data kinds and epoch cancellation. The old unnegotiated mode remains media-disabled even with unsolicited VP8 map. No AV parser dependency, codec/Steam, native socket/TLS or broadcast claim. Actual affected15×3, separate [independent native localhost receiver](examples/classic-rtmp-local/README.md) actual2 (eight exact body/ACK pairs and cancel before media); stable portable0.3 and secure0.4 unchanged. [Scope and receipt](docs/RtmpClassic.md).

Actual coherent portable0.4 aggregate strict472 functions/14 modules zero diagnostics and exact10 files/24 each Source/WBC/native (72 executions, no fail/skip/unsupported); same exact product/test and WangHttp lock as the reviewed development source. [Aggregate receipt](docs/Streaming040AggregateReceipt.json). [Stable streaming-v0.4.0](https://github.com/neko233-com/wang-av/releases/tag/streaming-v0.4.0) exact38e36114: [independent actual immutable tag-installed](examples/installed-v040/README.md), strict477/15 and1x3 + marker, no unsupported/skipped. Prior streaming0.3 and native secure0.4 (pins streaming0.3) remain unchanged. The separate native localhost2 evidence above is from exact pre-version branch source, not a repeat on the tag.

Development [explicit pure secure classic identity](docs/RtmpSecureClassic.md): named sole handle factory with validated expectedName and rate, direct existing classic mode delegates. Actual affected18x3, no native TLS transport change, stable streaming0.4/secure0.4 immutable.

## Portable streaming0.5.0 stable

Explicit pure secure classic command identity extends only the sole named Publisher handle factory and direct classic methods, not native TLS. Exact version-only source and unchanged WangHttp lock, actual strict476/14 zero diagnostics, 11 files/27 cases each Source/WBC/native (81), no fail/skip/unsupported. [Aggregate receipt](docs/Streaming050AggregateReceipt.json). [Stable streaming-v0.5.0](https://github.com/neko233-com/wang-av/releases/tag/streaming-v0.5.0) exact4760dfd: [independent actual immutable tag-installed](examples/installed-v050/README.md), strict481/15 and1x3 + marker, first run green; stable streaming0.4 and native secure0.4 (pins streaming0.3) remain immutable. No native secure classic, codec or Steam/external scope.
