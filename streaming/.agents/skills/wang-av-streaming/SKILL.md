---
name: wang-av-streaming
description: "Independent bounded nonblocking HTTP media-segment transport; explicit monotonic lifecycle."
---

Use Wang 1.0.11 with this package's exact v3 lock and verified WangHttp dependency. Start only after explicit same-origin preparation. Use one trusted literal IPv4 endpoint and caller-owned monotonic `nowMs` for Start/Step/Take. Respect one-chunk backpressure, exact offsets, complete length and terminal state. Cancel when abandoned. Never add fallback TLS, redirect, external FFmpeg, retries/replay, or pretend fixed-length HTTP is a complete HLS player. `Connected` is a read-only connection observation. Run focused `wang check . --ownership --json`, `wang test . --group tests/SegmentFetch --strict -j1` and exact WBC/native mode; developer-only loopback fixture is separate.

Use the separate LiveQueue API for encoded packet staging only. Respect exact epoch/sequence, per-track timescales, keyframe/discontinuity restart, and one lease/ack. Discard detached old leases on generation change; do not infer codec authenticity or broadcast. Focused tests: `tests/LivePacketQueue`.

RTMP primitives only: exact simple handshake echo, complete serial fmt0/fmt3 message, explicit caps. Never infer authentication or publish; no external broadcast or runtime tools.

RTMP publish-command phase only after caller-owned simple handshake. Bind exact generation, drain/ack complete wire lease, enforce hard peer window/current chunk and exact AMF status. Require actual server `vp08` decode/forward capability, not local encode-only. Separate VP8 payload constructors and synthetic localhost proof do not make a complete network publisher or capture pipeline. Unsupported profile must fail closed.

Named owner stable streaming0.3: `CreateLiveQueueHandle` returns `Streaming.LiveQueueHandle`, `.Lease(epoch)` returns `Streaming.LiveLease`, exact same existing sole queue and detached fields; no extra authority/explicit byte copy, no allocator/zero-copy claim. Always validate epoch/sequence before sink, explicit Ack only after accepted bytes; actual aggregate21×3, independent installed strict475/15 and1×3 verified on exact tag source before tagging. Native secure0.3 retains portable0.2 pin.

Native secure0.4 dependency-only candidate repins exact stable portable streaming-v0.3.0 (official lock9fc35bef); unchanged native source actual local HTTPS9/RTMPS5, independent installed gate pending. Do not combine old secure0.3 with portable0.3 alias in one graph; old stable pin immutable.

Portable0.4 stable exact38e36114: explicit plain `CreateRtmpClassicPublisher(endpoint,app,streamName,audioRate)` and `QueueClassicBody` use the sole existing serial state, caller opaque AVC/AAC FLV bodies, dual config order, 44100/48000 declared cumulative floor AAC clock and bounded DTS/CTS; legacy false remains media-disabled. No AV dependency or codec/TLS/Steam. Actual pure aggregate24×3 strict472/14; separate earlier exact native localhost2 with AV0.11 builders, no tag runtime repeat. Independent exact pure tag-installed actual strict477/15 and1x3 + marker; secure0.4 remains pinned streaming0.3.

Development pure secure classic identity: explicitly select `CreateRtmpSecureClassicPublisher` with expectedName and 44100/48000 declared rate; same existing handle and only direct ClassicPublished/QueueClassicBody. Native owner must independently verify TLS/endpoint and simple handshake; pure identity is not authentication. Prior plain and VP8/legacy modes unchanged, actual affected18x3. No native RTMPS/codec/Steam scope yet.

Portable0.5 stable exact4760dfd: same pure secure classic explicit factory and direct existing handle authority, actual aggregate27x3 strict476/14, exact independent installed strict481/15 and1x3 + marker. No native transport/TLS, codec, Steam or fallback claim; do not repin secure0.4.
