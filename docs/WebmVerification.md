# WebM finite visible intra-only VP8 mux verification

Implementation follows [RFC 8794 (EBML)](https://www.rfc-editor.org/rfc/rfc8794.html),
[RFC 9559 (Matroska)](https://www.rfc-editor.org/rfc/rfc9559.html),
[WebM container guidelines](https://www.webmproject.org/docs/container/),
and the encoded frame envelope in [RFC 6386](https://www.rfc-editor.org/rfc/rfc6386.html).

Actual 2026-12-30 official Wang 1.0.11 scoped Apple ARM64,
product source 4491d07a67493b749f6df4d2ac8d5968e13a9c49,
compiler SHA-256 da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b.
Existing exact AV dependency lock unchanged. Direct roots and derived public
wrapper strict ownership 0. Affected tests 2/2 each VM, WBC and native.
Native wrapper CWANG0/plugins-off, compilation with installed Git transport
disabled and no C tools, actual execution empty tool PATH.

Actual independently encoded synthetic input: 3 visible 16×16 intra VP8
frames at requested 30000/1001, packet lengths 391/391/384 bytes, encoded
with libvpx via the existing independently pinned maintainer FFmpeg
(SHA-256 591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e).
Source RGB formula per frame f=0..2, x/y=0..15:
r=(17+71*f+29*x+11*y)%256; g=(39+43*f+7*x+37*y)%256;
b=(101+19*f+13*x+23*y)%256. Existing FFmpeg rawvideo input
16x16 RGB24, 30000/1001, yuv420p, libvpx, GOP1,
keyint_min1, lag-in-frames0, auto-alt-ref0, three packets in IVF.
The small original deterministic synthetic IVF fixture in tests/resources
is independently verified by the maintained oracle.

Actual Wang-produced source and public wrapper native WebM all byte-identical,
1551 bytes SHA-256 7dfec375bb02cbf50fcf6bbb939c8a19bbe3d229fa50ccf83677a2d59d686df3.
Finite EBML elements, exact SeekHead/Cues offsets and unmodified VP8 packet
payload. Millisecond timebase 1/1000, frame PTS 0/33/67 and durations 33/34/33,
total 100 ms (rational original 100.1 ms, nearest absolute tick; no exact
rational false claim). Independent FFmpeg showinfo verifies three decoded
actual keyframes/timing. Independently decoded WebM RGB equals decoded source
IVF exactly (2304 bytes; SHA-256
9dd7714453cf8806719b71cf1825e91db657dd5e1b75376d434aeef5034e2484),
and independent seek to the second keyframe yields its exact pixels.
Full actual encoded-packet structural, output and Cluster budget, interframe,
wrong dimensions and malformed refusal controls. No full entropy validator,
RGBA encoding, audio, interframe, VP9/AV1 or streaming claim. No FFmpeg,
C tools or other external runtime dependency in the library.

Independent verifier usage:

    python3 scripts/verify-webm-vp8.py --ivf tests/resources/WebmVp8Fixture.ivf --webm-hex /path/to/actual-wang-fixture.hex --ffmpeg /absolute/verified/ffmpeg --ffmpeg-sha256 <verified-sha256>

For the wrapper fixture, use a derived isolated package with the same
manifest/lock except entry tests/WebmVp8MuxFixture.wang, confirmed installed
dependencies, and pass the exact three complete packet hex arguments
obtained from the checked synthetic IVF record. Run source or native,
never pass raw pixels or IVF headers to the mux.

## Exact SHA-256 identities

- src/Webm.wang: 94b0a6128fc6a01dc379746636d8c7d2334d94bcb29adff83bb754a578df9a4f
- src/Av.wang: 6d7f3b9ca6cd7da87a60c2a9edcc731997de1645f721927914eee9907e8fafbd
- tests/Webm.test.wang: 3a23c2b95e7ad0201095d2ee3280dd47bd1dc56b302e171ad03d6c4544328d6b
- tests/WebmVp8MuxFixture.wang: aafa02ff076222525e56840ea39672d2aed9ec9e4586882bf477c0ff7a452e69
- tests/resources/WebmVp8Fixture.ivf: 72004aba8fb38049b3503c1ec6cc17c07995144b240ff43aabc415a6ac61eb2b
- scripts/verify-webm-vp8.py: 2bd70e90fdd96bc104163fdbaa5d2c095f968d2c30ce3041259d190155352928
- wang.lock: 64ae8552cf2aa41d2ddf3ab5e3b00a1c4ab6619ad15e50d726a96344fee3dc3a
- wang-toolchain.toml: 393ee1301547e9c5fb952f9daa9531eef91db7ae57c2796e5238b7bf45282af3

Exact private actual receipts SHA-256:

- final-check.out: f7faeffbf708d489cd4204981c798e6560945914f395bfc90bb510757c8567cd
- final-vm.out: e12a0d3fe0f76adc51691dbfad06c24a071bf705e6996804c00dd3f23bddcc86
- final-wbc.out: f8eb92d162b626d248f7bfd63493d4d08c7f7e6f8f1a9b724620febc6acc4931
- final-native.out: 1de1195ece8f43f626d13398ca3a8d734bab14d84a00c3413791e57ac6f071b4
- public-check.out: 48af698121101f0e931805eaa7208c5bd323a00762e79c73e4937108744be304
- public-fixture-check.out: 533e75950530bef4ba8e8f2936c652b5306f4601994b8b9819e4ed01a0db448a
- public-build.out: cfe2361832c566942143d624f3b8615421fbb24e5b2ebbb6beec66be9109d7f4
- public-native.hex: 3d731c996f73fb6a58bb8c75bc7f3aaa33da0227855fab1b96e7e5da34629b1c
- independent-oracle.json: 5fbc350c80f87bf79e2066e35d4b85efffb613a2b33d937709ba508d9d02f63b
