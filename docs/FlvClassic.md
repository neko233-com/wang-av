# Bounded classic AVC/AAC FLV bodies (development after AV0.10)

One owner `FlvClassic` constructs **message bodies only**, using the existing sole strict AVC/AAC framing modules. Result `FlvBody` reports `Ok, Error, Kind, Timestamp, Data`; on failure the data is empty and no type/time is published. Complete body cap ≤0xffffff bytes (caller may choose smaller). Positive output is one detached prefix + payload body, no retained view or queue.

- `Av.FlvAvcSequenceHeader(config,maxPayloadBytes)` constructs kind9 timestamp0, legacy AVC sequence header `1700000000` then exact strict raw configuration (one High100/level41 SPS/PPS, four-byte NAL lengths, optional canonical suffix).
- `Av.FlvAvcPicture(raw,dts,pts,maxPayloadBytes,maxNals)` constructs kind9 at caller-provided unsigned32 ms DTS, AVC packet type1 and frame-type hint from the existing strict homogeneous type5 (IDR) or type1 VCL header admission. Composition offset is exact signed24 PTS−DTS; body retains all admitted AVCC4 bytes. Neither frame-type hint nor caller clocks prove complete/seekable decoded pictures or codec validity.
- `Av.FlvAvcSequenceEnd(timestamp,maxPayloadBytes)` constructs the explicit kind9 five-byte `1702000000` body at caller u32 ms.
- `Av.FlvAacSequenceHeader(asc,maxPayloadBytes)` constructs kind8 at timestamp0: canonical FLV AAC flags `AF00` plus exact validated 2-byte AAC-LC ASC. The flags are canonical even for mono/48k; actual declared sample rate/channels live in ASC.
- `Av.FlvAacRaw(asc,unit,maxPayloadBytes)` constructs kind8 `AF01` plus opaque payload from the existing typed AAC-LC unit carrier. Strict structural checks: exact matching mono/stereo 44.1/48k ASC, 1024 samples, nonempty payload ≤8184, frame length payload+7, index0..999999, start sample=index×1024, byte offset within reader logical bounds. Timestamp is zero-anchored floor(start sample×1000/rate), not sum of separately rounded frame durations. A caller-made carrier can satisfy these checks; no authenticated provenance, continuity, payload syntax or decode proof. This is not an ADTS-header passthrough.

The separate developer-only references extract exact AVC bodies from the earlier independently generated own 32×18/3-frame synthetic diagnostic FLV, and calculate opaque AAC goldens with independent Python rational arithmetic. AVC body vector includes sequence, three exact genuine preencoded frames with timestamps 0/33/67 and explicit end; prior developer-only decode parity is fixture custody only. AAC four ASC/clock profiles and exact opaque synthetic payloads including sync-looking bytes are structural tests, not actual audio decode. Neither reference is runtime code.

## Held optional genuine AAC observation

The separate optional developer oracle encoded own silence only. Its first check expected four frames but observed five complete 48k mono ADTS frames (70 bytes). A single approved correction reused the exact prior bytes; the external FLV copy then emitted an extra empty `AF00` before the canonical `AF001188` ASC and five exact `AF01` payloads. External clocks 0/21/43/64/85 ms differ from the strict cumulative floor 0/21/42/64/85. The extra empty configuration is not accepted by the strict builder. The optional oracle is held, no further retry, stereo generation or decode/PCM parity was completed. This is an observed external difference, **not qualification** or a product profile widening. See [held observation](FlvAacHeldObservation.json).

No outer FLV file/tag writer, mux ordering, RTMP session/queue/transport, encoder/decoder, complete codec/FLV interoperability, CBR/GOP, external service, Steam acceptance or physical broadcast claim. Root stable AV0.10 unchanged.

## Actual Wang qualification

Official Wang1.0.11 Mac ARM64 CWANG=0, standalone strict AVC93 functions/6 modules and AAC91/5, zero diagnostics. Two AVC body cases + three AAC body cases each Source/WBC/native (15). Exact package root facade strict577/29 zero and original AV6 + strict AAC5 + strict AVC3 + new FLV AVC2/AAC3 each Source/WBC/native (57; no skipped/failed/unsupported); exact official offline dependency lock unchanged. The five classic body entry points directly delegate to the one owner. See [exact actual receipt](FlvClassicReceipt.json).

Reproduce the independent developer goldens (not runtime):

```sh
python3 scripts/FlvAvcBodyReference.py --input /path/to/earlier-own-input.flv
python3 scripts/FlvAacBodyReference.py
```

The former input is the exact earlier synthetic video from the AVC framing reference; the latter is opaque synthetic nonmusical data. The optional genuine AAC observation above remains held.
