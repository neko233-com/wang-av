# Developer-only local HLS snapshot and finite fMP4 sample extraction

Actual independently installed graph: root AV branch pinned at exact public 362d0a0120cbdd79d134a0ef75906f19cf12456e and immutable portable streaming-v0.3.0 at da79c4bdcea3ed22999e594fc2a26e563e0700cd, three exact transitive dependencies. Official generated v3 lock 6c1a6a6e44baf37c24c70a5ff2bd43b6d1711d3eece657daa3b02b07890945ac unchanged. Stock Wang1.0.11 macOS ARM64 CWANG=0 strict811 functions/35 modules no diagnostics and genuine native AOT. This exact AV branch is development source (not AV0.8 stable).

Independent disposable local peer generates the same previously qualified 1564-byte single-track finite synthetic MPEG-4 Part2 fMP4, stands up literal 127.0.0.1 ephemeral HTTP with bounded requests, sends an actual 180-byte selected media playlist, map byte range 0–838, media range 839–1496 and tiny fragmented HTTP chunks. Wang existing cursor and Streaming fixed-body Fetch lease exact map/media bytes. Map checks only top-level ftyp/moov framing, not initialization semantics or generic moov parsing. Existing AV incremental single-track fMP4 sample extraction yields two exact opaque elementary payloads 321/217 bytes, offsets120/441 relative fragment, DTS/PTS0/8192 and duration8192 ticks each. Independent developer parser confirms actual track timescale16384; playlist duration1s. Caller keeps sample witness private until transport and demux Finish. Exact successful ack advances sequence42→43 and timeline0→1000000µs. No general codec decoding, RFC HLS codec compliance (MPEG-4 Part2 payload is intentionally opaque), DRM, adaptive bitrate or actual playback.

Three native local cases pass: full exact, wrong Content-Range rejected before body then explicit retry, truncated first attempt after451 bytes (first complete sample and prefix next) discards all partial result then explicit retry. Both retry modes refetch map and media and reject stale attempt ack; no cursor advance before final exact sample extraction and completion. All three finish exact same map SHA256 d7bc6aa67c9e7cc9acd6766883f74e243cd7e3533633b84abb3340ef698bb16e, fragment SHA256 f0ed803f10e0baff0ee79fd20615511e8e1358825aa9babda89112635f371730, independent elementary stream SHA256 3de7d1999a8b6a570a8b107fe5b4f14e8c8c9613579418eb9c1e906e67e72153. [Actual receipt](QualificationReceipt.json). No external media service, user content, hardware or production throughput claim.

## Reproduce in privately owned scratch

Separate official acquisition of exact portable streaming tag first (plus WangHttp), then AV exact reachable branch (plus ByteCodec/WangJson). Keep the actual final manifest and checked-in lock unmodified; use separate WANG_HOME outside application source. Do not group differing same-origin selectors or fabricate a lock. With Git transport disabled after exact acquisition, run:

```sh
CWANG=0 GIT_ALLOW_PROTOCOL=none wang get .
CWANG=0 GIT_ALLOW_PROTOCOL=none wang check . --ownership --json
CWANG=0 GIT_ALLOW_PROTOCOL=none wang build . --target macos -o built
python3 VerifyHlsFmp4.py <reviewed-developer-FFmpeg> built/wang-hls-fmp4-local
```

Developer oracle verifies exact FFmpeg SHA256 591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e and exact real fixed fixture/opaque sample clocks/bytes, then starts temporary local peer. There is no shipped asset and no runtime invocation of a converter, decoder or developer script.
