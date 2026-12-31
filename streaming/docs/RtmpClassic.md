# Explicit classic opaque AVC/AAC RTMP Publisher mode (development)

The sole pure serial Publisher has a distinct plain command constructor
`CreateRtmpClassicPublisher(endpoint,app,streamName,audioRate)`, where
the caller declares 44100 or 48000 Hz AAC sample clock. No root AV package
dependency and no native socket or TLS authority. Existing constructor
`CreateRtmpPublisher(...,false)` continues to be media-disabled, including
if the peer sends an unsolicited VP8 capability map. An explicit
`requireVp8=true` still follows the existing VP8 negotiation. Classic
mode uses the existing non-enhanced connect/createStream/publish sequence;
`ClassicPublished()` is the explicit mode after Publish.Start, not
codec negotiation/verification.

One method `QueueClassicBody(epoch,kind,timestamp,body)` admits caller-owned
ordinary FLV message bodies, not whole FLV tags. The transport only checks
prefixes and the declared serial profile, not AVC/AAC payload syntax or
ASC/sample-rate consistency. Caller may use the separate strict root AV0.11
FlvClassic helpers, but this package neither imports nor duplicates those
parsers. No provenance/decoder claim.

- Exact epoch and published classic mode, empty shared output queue and no
  active lease, body ≤4096, existing encoded serial wire cap8192, nonnegative
  u32 ms clock. Video kind9/CSID6 configuration first at zero:
  `1700000000` plus nonempty opaque bytes. Then audio kind8/CSID4 config
  at zero: exactly four bytes `AF00` + two opaque ASC bytes.
- No media until both configs accepted. AAC kind8 `AF01` + nonempty opaque
  body, at exact cumulative floor(index×1024×1000 / declared rate), index
  0..999999. This is declared sample-clock arithmetic only, not validated
  actual sample count. Video kind9 packet type1 with prefix 17 or27,
  first video picture hint17, strictly increasing per-video DTS after first,
  signed24 composition offset whose resulting PTS fits u32 ms. Opaque
  picture bytes, no actual IDR/picture completeness or reordering proof.
- Global DTS nondecreasing across media; the first audio timestamp0 must
  precede any nonzero video timestamp. After at least one of each media
  kind, exact video end `1702000000` at nondecreasing clock; no later media
  or reconfiguration. VideoEnded is true only once the queued end and all
  output have drained. It is not peer delivery confirmation.
- All admitted commands/media share existing QueueAt, one detached wire
  lease and exact one-shot AckSend, outstanding hard peer window and
  cumulative peer ACK. AckSend only after full caller send, no side output
  or replay. Epoch cancel retires pending body/lease; next fresh valid
  handshake epoch resets state. Hard-window blocked input only admits
  peer ACK under existing rule; no new interleaving, reconnect, timing or
  socket management.

Actual official Wang1.0.11 Mac ARM64 CWANG=0, package strict472 functions/
14 modules zero diagnostics. New classic3 + unchanged existing RTMP
session3, commands2, controls1, framing4, VP8 2 each Source/WBC/native
(45 actual executions, no fail/skip/unsupported). Exact offline WangHttp
dependency lock unchanged. Synthetic opaque bodies verify dual config
order, both rates, signed CTS/clock/cap refusals, unsolicited map disabled,
4096-byte body hard-window backpressure and actual simulated ACK bytes,
detached lease, stale token and cancel/rebegin. See
[RtmpClassicReceipt.json](RtmpClassicReceipt.json).

The pure reducer remains transport-independent. Separate [native literal-local
composition](../examples/classic-rtmp-local/README.md) with root AV0.11 and this
exact branch source passed eight ordered bodies and real cumulative peer ACKs,
plus cancel before media (two native cases); no actual TLS/RTMPS change, no complete RTMP, codec/CBR/GOP,
Steam compatibility, real account, external broadcast or physical media.
Stable streaming0.3, secure0.4 and root AV0.11 immutable.
