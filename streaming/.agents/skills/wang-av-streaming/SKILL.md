---
name: wang-av-streaming
description: "Independent bounded nonblocking HTTP media-segment transport; explicit monotonic lifecycle."
---

Use Wang 1.0.11 with this package's exact v3 lock and verified WangHttp dependency. Start only after explicit same-origin preparation. Use one trusted literal IPv4 endpoint and caller-owned monotonic `nowMs` for Start/Step/Take. Respect one-chunk backpressure, exact offsets, complete length and terminal state. Cancel when abandoned. Never add fallback TLS, redirect, external FFmpeg, retries/replay, or pretend fixed-length HTTP is a complete HLS player. `Connected` is a read-only connection observation. Run focused `wang check . --ownership --json`, `wang test . --group tests/SegmentFetch --strict -j1` and exact WBC/native mode; developer-only loopback fixture is separate.
