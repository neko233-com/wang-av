# Finite incremental EBML framing

`Av.CreateEbmlReader(maxStream,maxElement,maxElements,maxDepth,maxChunk,shortest)`
reads canonical wire element IDs (actual EBML ID range, including RFC9559
one-byte 0x80) and finite size VINTs. `shortest=true` requires minimum finite
size width, as the existing exact Wang WebM mux profile uses;
`shortest=false` accepts legal finite nonshortest size width, including an
independent writer's reserved eight-byte Segment size. Unknown-size sentinel
is always refused. No schema or Matroska track semantics are inferred.

Header events expose exact stream-relative start/data/end/depth. Call
`EnterMaster()` immediately on that header only if the caller's schema
requires a master; otherwise the next `Push` yields a leaf span in the
caller's current chunk, with exact offset/count and payload cursor. No
payload copy or retention in the reader. Empty leaf/master is explicit.
Master-close events may consume zero bytes; drain them with an empty input
before `Finish`. Every header and leaf read is bounded by the exact parent,
stream and explicit element/count/depth limits; depth ≤32, chunk ≤1MiB,
maximum elements ≤1,000,000, fixed 12-byte header scratch and preallocated
scalar stack. Terminal malformed/truncate/cancel leaves no subsequent input
admitted. The caller owns input lifetime and schema validation.

The existing exact finite Wang WebM demux reuses shared finite VINT size
helper with shortest policy unchanged. No live unknown-size Segment/Cluster,
lacing, arbitrary Matroska media or codec claim.

Actual Wang1.0.11 Mac ARM64 stock0 strict ownership zero (345 functions /
17 modules); new generic3 and existing exact WebM demux2 passed each
Source/WBC/native, zero skipped/unsupported. Tests exercise one-byte nested
headers/spans/empty leaf and drain, canonical IDs and independent size-width
policy, unknown-size refusal, virtual 8-byte size, parent/depth/count caps,
truncation/cancel. `EbmlReaderReceipt.json` records exact source/lock and raw
qualification digests. AV v0.6.0 immutable predates this source.
