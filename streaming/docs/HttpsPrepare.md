# Pure HTTPS segment request preparation
The portable Streaming package's `PrepareHttpsSegment` prepares an exact
GET wire image with explicit identity encoding and optional bounded range.
It shares the existing strict path/same-origin/range checks with
`PrepareSegment` and delegates the actual URL host/trusted-name and literal
IPv4 endpoint/port binding to locked WangHttp `PrepareHttpsBytesRequest`.
No DNS, CA verification, socket, TLS or plaintext retry occurs here.
The separate native secure package independently enforces label/CA/name
and ALPN before transport; no native dependency is imported here.

Actual Wang1.0.11 Mac ARM64 stock0, unchanged WangHttp355ef187 lock:
strict0 422 functions/14 modules. New exact HTTPS request/negative controls
1×Source/WBC/native; original HTTP request/response/clock/cancel 4×each,
zero skipped or unsupported. See [HttpsPrepareReceipt](HttpsPrepareReceipt.json).
No physical or external network or actual HTTPS fetch claim. This is a
development source checkpoint; earlier portable streaming-v0.1.0 remains
immutable and predates this helper.
