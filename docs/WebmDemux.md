# Bounded finite WebM sample extraction (development source)

`Av.CreateWebmDemux(maxStream,maxFrames,maxSampleBytes,maxChunk)` admits the
exact finite single-track visible VP8 profile emitted by the existing Wang
WebM mux: finite shortest EBML VINT, exact EBML/SeekHead/Info/Tracks and Cues,
one Cluster / one BlockGroup / one Block plus explicit BlockDuration per
sample. TimestampScale is 1,000,000 ns, signed relative Block time is
checked against the cue and exact sample timeline, and every cue offset and
master extent is checked. No unknown-sized masters, lacing, interframes,
other codecs or arbitrary WebM metadata. VP8 envelope validation is shared
with the existing mux, not duplicate entropy validation or general decode.

One bounded cues buffer (27 bytes per caller-capped frame, ≤32,768 frames),
149-byte header scratch and one caller-sized sample scratch (≤64MiB), no
whole file or Cluster payload retention. Call `Push(chunk,offset)` and retain
unconsumed input tails; positive `Consumed` is authoritative. `PendingSample`
blocks further processing until one detached `Take`; exact payload bytes,
stream-relative offset, PTS, duration, dimensions and timestamp scale are
returned. `Finish` requires complete exact Segment and all Takes; malformed,
truncated, trailing or `Cancel` is terminal. Previously detached sample
prefixes are not proof of complete WebM. Caller retains input ownership and
must explicitly cancel an abandoned session. No file, transport, playback,
external process or hardware claim.

Actual official Wang 1.0.11 Mac ARM64 stock0: strict ownership zero
(329 functions / 15 modules); two new and two original mux tests passed
in each Source, WBC and native, zero unsupported/skipped. Signed relative
−1, unknown-sized/lacing/interframe/short-parent/byte/sample limits,
truncated/trailing and explicit cancel controls exercised. Initial test-only
hash mismatch was hex-text versus raw-byte SHA; raw receipt preserved and
three independent exact digest expectations corrected, no product change.
Independent existing 1,551-byte synthetic reference WebM, freshly extracted
by Wang source and native (identical) and independent FFmpeg packet copy:
391 / 391 / 384 payload bytes, offsets303/730/1157, PTS0/33/67 ms,
duration33/34/33 ms; independent decoded timing agrees. Output record SHA256
4e43957530fb034d00928f91f4bfea40a54ef62c9d975549f68430c5a4268c67.
See WebmDemuxReceipt.json and maintainer-only `scripts/verify-webm-demux.py`.
No runtime FFmpeg. Immutable AV v0.6.0 predates this development demux.
