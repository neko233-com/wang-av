# Named portable live queue owner and lease

`Streaming.CreateLiveQueueHandle` is a public named `Streaming.LiveQueueHandle`
for external applications to store in a typed owner field without naming a
private child module alias. It delegates all existing queue methods to one
private original `LiveQueue`, including Offer/Lease/Ack/BeginEpoch/Close,
Count/BytesUsed/HasLease and Ready/Epoch. `Lease` returns a named
`Streaming.LiveLease` with the same detached fields as the existing packet;
no second queue state/byte ring or explicit additional payload copy. The
existing inferred factory remains unchanged. No runtime allocation/heap
retirement/zero-copy performance claim. Caller discards stale detached
leases explicitly after epoch change; no codec or transport authority.

Actual official Wang1.0.11 Mac ARM64 stock0 strict ownership zero
(467 functions /14 modules), full portable candidate21 tests each
Source/WBC/native, zero skipped/unsupported. New named external-style owner
field and detached packet lifetime after Ack/queue reuse, pressure/stale
sequence/reconnect high-water controls; old twenty cases unchanged. Exact
lock unchanged. An independently installed consumer and immutable
streaming-v0.3.0 release still required. Native secure-v0.3.0 pinned prior
portable0.2 unchanged; no native transport, external broadcast or physical claim.
