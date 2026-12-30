# Strict raw AVC framing (development after AV0.10)

`Av.InspectHighAvcConfig(raw,maxConfigBytes)` admits one narrow AVCDecoderConfigurationRecord: version1, profile byte100 (High), level41, exact reserved bits, four-byte NAL lengths, exactly one nonempty SPS (minimum5 bytes) and PPS (minimum2 bytes). Their header forbidden-zero/reference/type fields are checked; SPS profile/compatibility/level header bytes must match the record. Exact optional High-profile suffix declares chroma_format1, 8-bit luma/chroma and zero SPS-extension NALs; absence is explicitly allowed and does not certify chroma/bit depth. The returned offsets and lengths refer to the caller's input, not retained views. Config cap ≤65,536 bytes. The record/header declaration alone does not validate RBSP/SPS/PPS contents or parameter-set associations.

`Av.InspectAvcc4AccessUnit(raw,dts,pts,maxBytes,maxNals)` admits a caller-designated complete raw AU envelope, cap ≤16 MiB and 256 NALs, exact positive four-byte lengths (minimum2 bytes each), exact end, forbidden-zero bits and one homogeneous VCL class (type5 IDR or type1 non-IDR). Optional SEI/AUD/filler NALs must have zero ref-idc; IDR must have nonzero ref-idc. Unknown/other NALs or mixed IDR/non-IDR VCL refuse. At least one VCL is required. The read-only scalar result describes NAL count/type class, not actual picture completeness, decoder success, slice identity, seekability proof, order or absence of in-band corruption. Caller-supplied DTS/PTS are checked unsigned32 milliseconds; PTS−DTS must fit signed24. `CompositionBits` is the exact 24-bit two's-complement representation, not encoded container data or a clock inference.

The old hex AVC/AnnexB APIs remain broader/prefix-permissive, with the exact same NAL type and length-accumulator scalar authority now shared with the strict module. No old validation/error/slice semantics are changed. New strict methods are additive.

## Actual

Independent developer-only self-generated three 32×18 frames (no audio) from a synthetic test pattern, declared High4.1, 0/33/67 ms, IDR/non-IDR/IDR. Exact finite FLV 1656 bytes parsed by the Python reference independently of Wang; config 44 bytes (SPS23/PPS6; suffix4) and complete AVCC samples 967/17/317 bytes. Independent reconstruction of Annex B 1338 bytes from exact SPS/PPS and NAL spans; real pinned developer-only FFmpeg decode of original FLV and reconstructed Annex B produces exactly equal 2592-byte tight I420, SHA256 `e1cb972feee5d109e9e3b54a17231282db06d5ced60a84ec4c8fcfa060a30a24`. This validates fixture custody, not any Wang decoder or real-time encoder. No external program is part of the Wang library/runtime.

Official Wang1.0.11 Mac ARM64 CWANG=0, standalone strict16 functions/3 modules zero diagnostics, 3 cases each Source/WBC/native. Package exact post-AAC reanchor strict564/28 zero, affected six original legacy cases + five AAC framing + three strict AVC each Source/WBC/native (42 actual executions), official offline no-update lock unchanged. Cases include exact genuine packet/config hashes, optional suffix absence and truncated/invalid extents, forbidden/mixed NAL classes and signed CTS/u32 edges.

See [actual receipt](AvcFramingReceipt.json) and [independent fixture vectors](../scripts/AvcFramingVectors.json). Maintainer-only portable reference script accepts an explicitly provided exact developer binary and fresh output directory:

```sh
python3 scripts/AvcFramingReference.py --ffmpeg /path/to/pinned-developer-ffmpeg --output /path/to/new-owned-scratch
```

The actual independent oracle ran the same framing/decode logic in private scratch. The published convenience script only changes path/fixture-output parameterization and the generated test helper spelling; no second run is asserted. The stable AV0.10 immutable tag has not changed.

This is AVC framing/metadata, not SPS/slice/entropy decode, PCM/AAC or H.264 encoding, complete AVC/FLV/RTMP compliance, production bitrate/CBR/GOP/Steam acceptance, device, timing validation of the original encoder, or external broadcast. The tiny independent video is not a Steam-compatible stream demonstration.
