# Native HTTPS fixed-length local peer qualification
`CreateHttpsSegmentFetch` binds the same caller literal IPv4 endpoint and
trusted name to both the exact locked portable Streaming request preparation
and native stock TLS pipe. Explicit CA DER, HTTP/1.1 ALPN, one absolute
monotonic deadline, 64KiB header and bounded 1..16384-byte chunk scratch.
No DNS, redirect, cross-origin request, decompression, chunked response,
plaintext retry, automatic retry, or full response accumulation. Each
positive Take returns detached bounded bytes and acknowledges the pending
chunk. Earlier prefixes remain incomplete until Done; discard on failure.
The exact final body chunk is withheld until authenticated peer close_notify
and reciprocal local ciphertext drain. Extra plaintext or raw EOF is a
terminal refusal even after Content-Length, not a successful final chunk.
This is a deliberately strict one-response Connection: close profile.

Actual official Wang1.0.11 Mac ARM64 CWANG=0, exact actual generated v3
dependency lock115aa51b (Streaming798c3b4 + WangHttp355ef187, clean
installed generations), strict0 485 functions/18 modules, fixture strict0
487/19. Actual independent synthetic localhost TLS1.3 nine cases:
full32769 and exact 206 range8193 bytes, reciprocal authenticated close;
wrong CA/name/ALPN zero HTTP request and output; raw truncation and extra
body each 28679 prefix bytes but no final chunk, explicit TruncatedTls and
ContentLengthMismatch; wrong Content-Range and redirect zero output.
Developer-only VerifyHttps.py creates disposable local identities and peer,
not a runtime dependency. To reproduce, acquire exact lock, disable Git
transport, check ordinary package, then copy package into owned scratch and
temporarily set its manifest entry to examples/https-loopback/Main.wang,
check/build native, restore original manifest byte-exact. Fixture proof is
not global HTTPS/RTMPS/HLS playback or WBC, all-platform, true external
media or physical device qualification. See exact QualificationReceipt.json.
