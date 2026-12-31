# Bounded stock TLS1.3 owner-local pipe (native development scope)

The independent native wang-av-secure package exposes `CreateSecurePipe`, with
`RawNoAlpn` (for an independently specified raw protocol) and
`Http1Alpn` (for HTTP/1.1). The caller separately supplies an exact
literal IPv4 endpoint and expected ASCII DNS name/IP identity, bounded CA DER,
and a monotonic millisecond clock. No network action occurs on construction.
No system trust, DNS resolution, plaintext downgrade, subprocess, automatic
retry, or application protocol is provided by this layer.

One owner has the native config, socket and TLS session. Fixed 16KiB cipher
input/output and plaintext windows, bounded Step, explicit Interest and
PollHandle are advisory registration only, not authority to separately
receive/send/close. After verified establishment, Write returns accepted
plaintext counts (not delivery confirmation), and caller must preserve
unaccepted tails. Read(length,now) returns the positive existing pending
length without consuming it; repeated calls may report that same length
even if a new requested limit is smaller. TakeRead returns one detached
owned slice and acknowledges it, no mutable borrow escapes. Subsequent
TakeRead returns empty until another successful Read. No per-Step allocation
claim, queue below application layer bounded by the stock TLS provider;
caller must drain, take, and explicitly cancel if abandoning the pipe.

Start admits a checked absolute handshake deadline; SetDeadline can only
change a future operation deadline after verified establishment and before
the preceding deadline. Clean closure requires explicit BeginClose, Read
returning authenticated close_notify after all plaintext, and outgoing
ciphertext drain. Raw TCP EOF without notify is terminal TruncatedTls.
Already delivered authenticated prefixes remain caller-owned; incomplete
application objects must be discarded under that protocol's contract. No
automatic destructor or peer delivery claim.

Developer-only independent synthetic localhost peer `VerifySocket.py`
uses Python TLS1.3 and fresh disposable local P256 CA certificates (no global
trust or user data). It is not a product runtime dependency. Direct
owner-safe source proof on official Wang1.0.11 Mac ARM64 stock0:
strict zero 92 functions/4 modules, actual ten native localhost modes;
32,769 synthetic bytes each direction raw/no ALPN and HTTP1, reciprocal
close_notify, truncation exactly 16,384 verified bytes then terminal
failure, wrong CA/name/no requested ALPN zero app bytes, deadline/cancel/
regressed clock accepted connection then EOF with no bytes, bad DER no
accepted connection. Receipt peer SHA256
e4f674d1595fbd61dfd4caea726b26a2dbf3fdbb1ab9ae5518b4a524fb180617.
Original whole preflight test in Source VM and native passed; WBC actual
unsupported E_WBC_INCOMPLETE Pipe::Start (native provider method scalar graph),
not a successful WBC transport. Retained explicit Preflight.wang probe
(explicit native/VM probe). The shared portable Streaming facade was not changed: actual Wang1.0.11 WBC eagerly resolved the native Pipe::Start even for an options-only facade import. This separate package preserves the prior portable aggregate and does not claim WBC support. No real external TLS/HTTPS,
RTMPS, broadcast, all-platform, hardware or general protocol claim.

## Independent package-local qualification

Actual exact independent package check strict0 41 functions/2 modules, explicit
Preflight Source VM and native 1/1 each, native fixture strict0 92/4, actual
all ten independent localhost cases repeated through the package-emitted
executable with the same peer SHA above. WBC actual exit1 unsupported1/1
`E_WBC_INCOMPLETE` Pipe::Start; no portable graph weakened. See
[QualificationReceipt.json](examples/secure-pipe-loopback/QualificationReceipt.json).
Independent installed consumer actual raw TLS cases and stable source tag secure-v0.1.0 now verified, exact f30ef983. That immutable tag predates HTTPS below.

## Native HTTPS fixed-length transport (development)

The separate package entry now retains the prior pipe API and adds
`CreateHttpsSegmentFetch`. It uses the exact independent portable Streaming
request/response preparation through the generated Git lock; the portable
package never imports this native provider. Explicit CA/name/HTTP1, bounded
one pending chunk and exact Content-Length/206 range, final withheld until
authenticated close and local drain. Actual native nine synthetic localhost
cases, strict0 485/18 and fixture487/19. See
[HTTPS qualification](examples/https-loopback/README.md). No RTMPS, full
HLS player, external network media or portable WBC claim.

Initial version-only native 0.2.0 candidate retained prior source/lock. Prior stable secure-v0.1.0 remains immutable.

The 0.2.0 candidate now pins immutable portable component
streaming-v0.2.0 (28cd890) via actual generated lock623c4085. Native
HTTPS affected regression actual strict0 519/18, fixture521/19 and
all nine local cases identical. Previous independent branch/transitive
acquisition failed the Wang1.0.11 grouped-pin boundary; no hand lock.
Independent installed native range17-byte and bad-CA local consumer subsequently passed on exact source0b2539d and three-row lockef7b583e. That source is now immutable secure-v0.2.0; no post-tag runtime repetition. See examples/https-loopback/RepinReceipt.json and release record.

## Native RTMPS simple serial publish (development)

The independent native package adds CreateRtmpsPublisher, exact verified
raw TLS followed by simple handshake and actual portable Publisher media
leases. Local five-case VP8 interop with ACK and authenticated close;
encode-only/CA/name/echo refusal. See
[RTMPS qualification](examples/rtmps-loopback/README.md). No external
broadcast or generic protocol/WBC transport claim. Stable secure-v0.2.0
remains immutable and does not include this later source.

The initial native secure0.3.0 development candidate retained the source and exact
portable streaming-v0.2.0 lock from the native RTMPS five-case proof. The
prior secure-v0.2.0 remains immutable; the new stable proof follows.

Stable [secure-v0.3.0](https://github.com/neko233-com/wang-av/releases/tag/secure-v0.3.0) exact50b619350117ed0f37fd6222ccdbc02eb0f9a4f5: independent installed strict550/20 and native synthetic local verified publish/badCA two cases; actual 391B VP8 decoded by independent developer oracle to exact384B I420, remote ACK705 of722 wire bytes, reciprocal close_notify, badCA zero application/media. Exact generated lock53aa01df2def55af55337ab20d61ff73728e810ff1efc097cf9e05297f306afd; branch runtime not repeated after immutable tag. Native-only separate component, no external broadcast or portable WBC.

## Native secure0.4.0 dependency-only candidate

Exact stable portable streaming-v0.3.0 pin da79c4bdcea3ed22999e594fc2a26e563e0700cd via official generated lock9fc35bef8128413b0e4d6b438b92802880cd14800a98bc246f50124b50744638; WangHttp unchanged. All four native source files unchanged. Actual official Mac ARM64 strict558/19; HTTPS fixture strict560/20 nine real local cases and RTMPS fixture strict561/20 five real local cases, exact previous scoped outcomes including authenticated close, wrong CA/name with zero application bytes, independent VP8 packet decode. [Repin actual receipt](examples/RepinV040Receipt.json). Independent installed consumer gate required before stable source release. Prior secure-v0.3.0 immutable still pins portable0.2. No external broadcast, arbitrary ingest, portable WBC or runtime external process.

Stable [secure-v0.4.0](https://github.com/neko233-com/wang-av/releases/tag/secure-v0.4.0) exact ada2af4fe82e355cac23db58a89ced0b7ea60417, independent installed native four localhost cases passed: HTTPS17-byte range with authenticated close and wrong CA zero HTTP request; negotiated VP8 RTMPS real ACK705/722, exact independent decoded384-byte I420, reciprocal close and wrong CA zero application. Official generated three-row lock e924104083623eb94ba3a381b825ad02a59849b369d6860a1e184930a9fc3ca9 unchanged. [Independent installed fixture and receipt](examples/installed-v040/README.md). Exact branch runtime before immutable tag, no repeat posttag; unchanged native source and no external broadcast/portable WBC claim.

## Native explicit classic RTMPS (development)

Exact stable portable0.5 repin and [classic local proof](examples/classic-rtmps-loopback/README.md): sole existing TLS Pipe and named reducer, explicit classic constructor/current mode, opaque bodies, clean close requires final local media drain and exact cumulative peer ACK. Actual old HTTPS9 + RTMPS VP8 5 + new classic3, verified local TLS, eight body/ACK pairs, cancel before media not clean, wrong CA zero application. No codec/Steam/external/physical/WBC native claim; stable secure0.4 remains immutable.

## Native secure0.5.0 stable

Version/description only after exact native source + stable portable0.5 repin. Previous product actual strict574/19 and native17 local cases (HTTPS9, VP8 RTMPS5, explicit classic3); no repeated old14 for metadata-only change. [Stable secure-v0.5.0](https://github.com/neko233-com/wang-av/releases/tag/secure-v0.5.0) exactb3b4f28: [independent immutable tag-installed native classic3](examples/installed-v050/README.md) passed first run, strict1073/48 zero. Prior secure0.4 tag pins portable0.3 unchanged. No external/Steam/codec/physical or native WBC claim.
