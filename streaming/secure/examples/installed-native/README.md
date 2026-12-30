# Independent installed secure consumer
Actual official Wang1.0.11 stock Mac ARM64 CWANG=0 used the exact public
branch package `streaming/secure` f30ef983, official source resolver
generated this unchanged lock, exact clean installed tree and source
verified. It is now the equal immutable component source tag
`secure-v0.1.0`. Runtime proof was performed on that branch pin, before
tag creation; no post-tag runtime repetition is claimed.

Run with the declared official compiler and an owned cache/sandbox:
`wang get . --install Secure --commit f30ef9839e134b6188e5ed8cb1d4a68ee972f257 --reachable`
then verify the exact supplied lock and source tree, disable Git transport
and `wang check . --ownership --json`, `wang build . --target macos -o <owned-output-dir>`.
Developer-only synthetic localhost `VerifyInstalled.py` accepts the built
executable path, creates disposable CA/server identities, checks exact
17-byte greeting and 14-byte reply with authenticated close_notify and
bad CA zero application bytes. No external destination, system trust store,
device or runtime external program. Only native transport qualified;
WBC native-provider refusal remains explicit in the package receipt.
See QualificationReceipt.json for exact actual proof.
