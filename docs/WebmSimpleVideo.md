# Independent finite WebM single VP8 track / SimpleBlock

`Av.CreateWebmSimpleVideoReader(maxStream,maxMetadata,maxElements,maxSamples,maxSample,maxChunk)`
uses the generic finite nested EBML framing authority. First independent-writer
profile: required WebM EBML header, Info TimestampScale, exactly one video
TrackEntry #1/V_VP8, dimensions, optional positive DefaultDuration, bounded
finite Clusters with Timestamp and visible keyframe SimpleBlocks. The signed
relative block timestamp adds to Cluster time and must increase strictly;
track VINT 0x81, flags exactly 0x80. Shared existing VP8 envelope check only,
not entropy validation. No lacing, interframes, unknown-sized elements,
other tracks/codecs/encryption/BlockAdditional or generalized WebM player.
Recognized SeekHead/Cues/Tags and other allowlisted optional non-media leaves
are skipped as opaque bounded metadata, not validated indexes/integrity;
unknown fields refuse. Explicit DefaultDurationNs (0/unknown if absent) is
track metadata, never invented per-sample duration ticks; PTS stays exact
with separately returned TimestampScaleNs.

One bounded caller-sized sample scratch, 4-byte block header, 64-byte
interpreted metadata scratch, fixed bounded generic reader stack. Explicit
maxMetadata ≤4MiB and sample cap≤64MiB, max samples≤32,768; no whole-file or
Cluster buffering. `Push` observes caller-owned chunk/offset, returns
Consumed, one detached `Take` blocks progression, then exact `Finish` or
terminal `Cancel`. An earlier detached prefix is not proof of completeness.
No implicit network, external runtime or hardware.

Actual official Wang1.0.11 Mac ARM64 stock0 strict0 368 functions/18 modules,
two affected cases each Source/WBC/native, zero skipped/unsupported. Initial
strict while-loop fallthrough refusal retained; explicit bounded iteration
corrected. Actual independent finite WebM copied from prior synthetic IVF
by developer FFmpeg: 1,693 bytes SHA256
039f6c8adb45f6a4c9377ae84cc8fc6acf25dd4f76dcb4fc647380e6cf615392;
source/native extraction identical to independent packet-copy raw payloads
391/391/384, offsets455/853/1251, PTS0/33/67 ticks at 1,000,000ns,
DefaultDuration33366666ns independently read (decoded frame durations all
33ms). Explicit signed relative time, short/cap/truncation/lacing/interframe,
unknown-size/other codec/block addition/trailing/cancel and detached controls.
See exact WebmSimpleVideoReceipt.json and developer-only oracle, no runtime
FFmpeg. Reference writer TrackUID is not a reproducible deterministic field;
immutable test bytes are the exact observed synthetic reference. Stable
v0.6.0 predates this source.
