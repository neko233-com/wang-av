---
name: wang-av-secure
description: Explicit owner-local bounded native Wang stock TLS media pipes, trust and readiness; not generic HTTPS/RTMP.
---
Use the pinned Wang1.0.11 target and native CWANG=0. Import this separate
package only into native-scoped consumers. Explicitly supply literal IPv4
endpoint, independently verified name, bounded CA DER, and monotonic ticks.
Drive Step/PollHandle/Interest without transferring socket authority. Keep
exact unaccepted write tail; Read admits a pending length and TakeRead
detaches it once. Do not treat accepted bytes as peer delivery. Close only
after authenticated peer close_notify and local outgoing drain. Explicit
Cancel on abandon. No plaintext fallback, external command, trust-store
modification or unsolicited broadcasts. Actual developer proof uses
disposable synthetic localhost peer; WBC/native provider parity unavailable.
