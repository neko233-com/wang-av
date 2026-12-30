# wang-av-streaming guidance

Load [the package skill](.agents/skills/wang-av-streaming/SKILL.md). Use canonical Wang 1.0.11 as declared in adjacent toolchain sidecar; exact v3 dependency lock, CWANG=0, no hidden media converters or system C toolchain. Keep network test traffic on explicit synthetic loopback only; production endpoints require caller authorization and separately qualified protocol/TLS. No routine large tests. Preserve fixed buffer caps, monotonic and socket ownership, no implicit retry/replay; document exact supported and refused scope.
