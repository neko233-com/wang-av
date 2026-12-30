# Pure RTMP media accounting and secure command identity
The existing portable RTMP command reducer can now queue negotiated VP8
SequenceStart, visible keyframes and SequenceEnd. One wire lease and exact
epoch/token acknowledgement share the same hard peer window and sent byte
counter as command/control output. A peer ACK is independently lifted and
checked against actually acknowledged wire sends. Invalid state, pending
lease, stale epoch, geometry change, duplicate timestamp or malformed
packet refuse before accepting media. First frame may share timestamp zero
with SequenceStart; subsequent frame timestamps strictly increase and end
is strictly later. Whole bounded serial wire message payload≤4096 bytes,
wire≤8192; no arbitrary interleaving, partial chunk stream, large-frame
codec throughput or delivery-guarantee claim. Caller must retain exact
unaccepted bytes and cancel abandoned generation, not replay.

Secure command builder emits exact `rtmps://trusted-name:explicit-port/app`
wire identity, not authentication or permission to send on plaintext.
The native sibling separately must verify exact CA/name and raw TLS before
RTMP handshake. Named owner wrapper delegates the same reducer and stores
no duplicate state; actual source/WBC/native pure tests unchanged except
added media-accounting proof. No actual RTMPS transport in this phase.

Official Wang1.0.11 Mac ARM64 CWANG=0 strict0 456 functions/14 modules;
Publisher3 + Commands2 + VP82 actual Source/WBC/native each, zero
unsupported/skipped. Exact existing genuine synthetic VP8 packet reused
to exercise hard peer-window block, checked cumulative ACK and release,
end lease and stale/cancel refusal. See RtmpMediaAccountingReceipt.json.
