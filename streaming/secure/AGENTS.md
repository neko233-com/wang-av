# Native secure transport scope
Target the declared official Wang version (see wang-toolchain.toml). Use
CWANG=0 stock provider. No fallback to older Wang, network protocol, system
trust, subprocess, or user-supplied unqualified provider. Maintain explicit
native-only scope; never import this package into a portable WBC aggregate.
Check exact affected source and independent synthetic localhost peers only.
Keep caps, partial I/O and trust/hostname/ALPN refusal before application data.
