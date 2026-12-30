---
name: wang-avmux
description: "Bounded finite sequential WebM VP8 and explicit caller-preencoded Opus mapping0 mux."
---
# wang-avmux

Stable avmux-v0.1.0 (52b9e81a): independent exact stable Av0.8/Audio0.9 and Wang1.0.11. Read `src/AvMux.wang` and `README.md`; `MuxVp8Opus` requires caller genuine visible VP8 packets/contiguous exact video µs durations, caller genuine Opus packets and exact 19B mapping0 OpusHead. Reject unsupported coded-channel/trim/timing/cap; no implicit PCM encoder, timeline-gap repair, seeking, external runtime, RTMP audio or broadcast. Preserve exact preSkip/discard, audible end equality, timestamp scale1000ns. Shared Av finite writer and Audio Opus TOC; never duplicate codec or writer. Actual strict749/41 and3×3, two genuine VP8 and three nonmusical preencoded Opus independently decode exact40ms source/native identical WebM956B. Independent exact tag installed strict755/42 and1×3 + marker; no broad playback/profile/physical claim. Developer FFmpeg oracle only, not runtime. Exact lock and receipt authoritative.
