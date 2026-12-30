# Incremental fMP4 sample payload extraction (development)
`CreateFmp4SampleDemux` owns the existing incremental ISO BMFF box
reader and bounded fragment metadata parser. First profile is an isolated
ordinary 32-bit moof followed immediately by one finite mdat (8/16-byte
header), one track and one trun, explicit default-base-is-moof/data offset,
exact complete mdat sample coverage. The ordinary moof header is reconstructed
only from exact admitted wire size/type, not guessed bytes. Metadata bounded
≤1MiB; sample caps and all extents checked before any sample payload retained.
One fixed caller-sized sample scratch, bounded to 64MiB, no complete mdat
accumulation. PushLimited adds an explicit offered input window to the
existing framing authority; older Push delegates the full offered window.
Caller retains exact input tail, observes Consumed, and must Take the one
pending detached sample before progression. Sample offsets are relative to
this isolated fragment source, exact DTS/PTS/duration remain track ticks
(negative signed CTS supported), Sync is container flag not decoded frame.
Finish succeeds only after exact mdat and all sample Takes; trailing input,
truncation or Cancel terminally refuses. Prior detached sample prefixes do
not assert a complete fragment until Finish.

Actual Wang1.0.11 Mac ARM64 stock0 strict0 306 functions/14 modules,
new4 plus prior framing3 and metadata3 (10 cases each Source/WBC/native,
zero unsupported/skipped), actual per-sample cap refusal before payload,
fragmented windows, detached reuse, malformed/truncated/cancel controls.
Independent maintainer-only exact previous synthetic 1564B MP4 and
658B isolated moof+mdat, actual source/native outputs byte-identical:
two samples321/217 bytes, offsets120/441 relative, DTS/PTS0/8192 and
duration8192 each, independent FFmpeg elementary payload exact538 bytes
SHA256 3de7d1999a8b6a570a8b107fe5b4f14e8c8c9613579418eb9c1e906e67e72153
and exact independent demux timing. See Fmp4SampleDemuxReceipt.json.
The script uses a pinned existing developer FFmpeg only, no runtime
external process. No moov/trex/init segment parsing, multitrack/multi-run,
arbitrary MP4/MOV samples, codec decoding, full HLS player or network claim.
Prior root AV0.5.0 immutable and predates this payload demux.
