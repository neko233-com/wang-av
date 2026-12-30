# Mov official 1.0.11 scoped verification

Actual 2026-12-30 Apple ARM64 official Wang 1.0.11 scoped target package.
Core commit `4491d07a67493b749f6df4d2ac8d5968e13a9c49`;
compiler SHA-256 `da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b`;
official scoped target receipt SHA-256
`7515e74d6a7ef41d7eb8e1fe5eaf632147aa6381407702826cabdab5a163d860`.

- Exact package entry and derived public wrapper fixture strict ownership
  diagnostics 0. Derived test-only package changed only its manifest entry to
  the fixture; source, dependencies and lock unchanged.
- Focused affected source VM, WBC and native tests: 2/2 each, no unsupported
  or failed tests. Native builds used CWANG=0, plugins off, no C tools.
  Existing exact Git source slots installed separately; compilation transport
  then disabled; native executable ran on empty tool PATH.
- Synthetic actual wrapper source and native fixture stdout bytes identical
  to independently parsed and FFmpeg-decoded source result. 1055-byte raw ARGB32 QuickTime; independent decoder verifies exact 315 bytes of RGB pixels over 3×7×5 frames. Time base 1/30000, rate 30000/1001, PTS ticks 0,1001,2002, each duration 1001; movie duration 3003 ticks, no audio.
  Independent decoder SHA-256 `591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e`,
  already installed FFmpeg (maintainer-only; no runtime dependency).
- This is a scoped small functional and malformed/budget test, not throughput,
  large data, all-platform, generalized codec, or memory-leak certification.

Generated actual binary SHA-256: `920b5c19a9a2b71f854f191274ab12171abdb57e23680041ba5ef9439b6d7157`.
Actual source/native hex stdout SHA-256: `7cb7101465b8d4bef71c3a8f027d13d7ff9808a68eab00069561c6b4343696ee`.
Actual decoder/structure receipt SHA-256: `a601569fad707dda07b937ef4587e1ee0dad84e80704a689908db33df3f57f6c`.

## Exact source and dependency identities

- `src/Mov.wang`: `74264010427f4659eca56dfa12671031ad7a6759a82830ce911c2ff3cc8a78fc`
- `src/Av.wang`: `220b0550d9b2a7ef730641e1a3919c78d53b0cab0cdf22542840ac9cbbd174dc`
- `tests/Mov.test.wang`: `286898958c8a3a04e335df39d00c7d80f4d6ebc48caf0887dd70f25a8a495669`
- `tests/MovInteropFixture.wang`: `e6ff507a8cd04697469fed6c68a15d101a0e370d6942caf7ef2788e1c0fe9bdf`
- `scripts/verify-mov-fixture.py`: `6c73fa818238a5c668fec2a5e24041cfb2094cdb6fa912988e6a56cb3de20167`
- `wang.lock`: `64ae8552cf2aa41d2ddf3ab5e3b00a1c4ab6619ad15e50d726a96344fee3dc3a`
- `wang-toolchain.toml`: `393ee1301547e9c5fb952f9daa9531eef91db7ae57c2796e5238b7bf45282af3`

## Exact actual scoped evidence SHA-256

- `mov-public-root-check.out`: `b0131f2e793166e584a8491e0a1eb1983d9bd55857f80e169efa6d3a5fccb647`
- `mov-public-fixture-root-check.out`: `f40a8435ae2bb2c0b0fe66049d72103869d4a42f5cff8d3d3b08ae28f3bef118`
- `mov-public-final-vm.out`: `d60ae7d9d74f215544ae49e99514a8893b2546a63e052b4b0c5b1b0dacf7e33a`
- `mov-public-final-wbc.out`: `cd26418f375dc34baa5ef0dcbd5720436186898147adfd9ffe0e1eb3b56b2477`
- `mov-public-final-native.out`: `7637130512270e66ae817a6384465662e728f37266804dedc5c150630fffd7cc`
- `mov-public-native-build.out`: `281a902617cf4e1908e7eff70c05112fd317ff2e13384eec34641b7f6f828bbd`
- `mov-public-native.hex`: `7cb7101465b8d4bef71c3a8f027d13d7ff9808a68eab00069561c6b4343696ee`
- `mov-vm-oracle.out`: `a601569fad707dda07b937ef4587e1ee0dad84e80704a689908db33df3f57f6c`
