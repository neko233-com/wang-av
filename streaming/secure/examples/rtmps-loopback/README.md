# Native RTMPS local VP8 publish (development)
One owner binds the same literal IPv4 endpoint, expected trusted name and
explicit CA DER to the stock raw/no ALPN TLS pipe and secure RTMP command
identity. No DNS, system trust, plaintext fallback, credentials, redirect,
automatic reconnect or replay. Native-only API is separate from the
portable Streaming package.

Only after verified TLS, exact simple v3 C0/C1, S0/S1/S2 and C2 handshake,
then bounded serial fmt0/fmt3 wire framing including extended timestamp.
Fixed 8192-byte wire scratch per direction, at most one active output lease
from the actual portable Publisher. Commands and negotiated VP8 sequence,
visible keyframe and sequence end all share the same hard peer window,
epoch/token, ACK lifting and wire counters. AckSend happens only when the
complete local plaintext was accepted and outgoing TLS ciphertext drained;
remote ACK is a separate checked receipt, neither is durable delivery.
Unsupported blocked nonACK interleave refuses; no arbitrary chunk stream,
large-frame codec throughput, audio, other FourCC or generic service claim.
Monotonic explicit deadline/refresh, cancellation retires this single-use
session; callers create a new epoch/owner without stale replay. Clean close
only after end media lease, authenticated peer close and local drain.

Actual official Wang1.0.11 Mac ARM64 stock0 exact stable portable
streaming-v0.2.0 dependency lock623c4085; strict0 547/19 and native fixture
550/20. Independent synthetic localhost TLS1.3 five modes:
verified RTMPS tcUrl/handshake/commands/peer ACK and actual VP8 packet391B,
705 acknowledged of722 total post-handshake wire bytes, exact independent
384 decoded I420 bytes and reciprocal close_notify; encode-only server
refuses media, bad CA/name zero RTMP bytes, wrong echo only1537 initial
handshake bytes then no C2/AMF. Existing synthetic packet independent
developer FFmpeg oracle only, never product runtime dependency.
See QualificationReceipt.json. To reproduce, an owned ordinary package
scratch may temporarily select examples/rtmps-loopback/Main.wang as entry,
strict check/build target macos, restore original manifest. Run the
developer VerifyRtmps.py with exact compiled executable, approved existing
decoder path and digest. No external endpoint, actual broadcast, hardware
capture, generic RTMP compatibility, all-platform or WBC transport claim.
Previous secure-v0.2.0 remains immutable and predates this source.
