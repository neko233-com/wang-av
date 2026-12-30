# wang-av

[English](README.md) | 简体中文

Wang 的音视频基础库，依赖 `wang-bytes`。

## 能力
- `WavPcm16(samples, sampleRate, channels)` / `ParseWav(hex)`
- `ResampleMono16(samples, fromRate, toRate)`
- `ListBoxes(hex)` / `HasBoxType(hex, typeHex)`（ISO BMFF 顶层 box）
- `MvhdDurationMs(hex)`（`moov/mvhd` v0/v1）
- AAC：`ParseAdts(hex, bytePos)` / `AdtsFrames(hex)`（profile、采样率、声道、帧长、raw blocks、采样数）、`ParseAudioSpecificConfig(hex)`（对象类型、采样率、声道配置）、`AacSampleRate(index)`
- H.264：`ParseAnnexB(hex)`（3/4 字节起始码、NAL 类型/ref-idc）、`ParseSps(payload)`（profile/level、宽高、色度、frame_mbs_only、VUI timing FPS）、`ParsePpsId`、`ParseAvcConfig`（avcC SPS/PPS/NAL 长度字段）、`AvccToAnnexB` / `AnnexBToAvcc`、`HasIdrFrame`

边界：容器/PCM 与 AAC/H.264 码流参数层（头部、参数集、帧/NAL 分帧、AVCC/Annex B 转换）。不包含 AAC MDCT/Huffman 频谱解码与 H.264 宏块/像素解码；样本重建使用 `wang-codec`/平台解码器。

## 测试
```bash
wang test tests/Av.test.wang
wang test --native tests/Av.test.wang
```

## 资源

- `src/resources/manifest.json`；`src/Resources.wang`：`ManifestJson`、`ValidateManifest`、`DetectFormat(hex)`、`ValidateMedia(hex)`
- `tests/resources/tone.wav.hex`、`clip.mp4.hex` 通过 `io.read_all` 加载，由 `tests/Resources.test.wang` 校验
- 新增 API：`WavSamples16(hex)`、`ResampleList16(samples, fromRate, toRate)`

Current canonical source entry `src/Av.wang`; exact v3 lock ByteCodec e5fda831 and WangJson2251a7d, normal named-source installation. Focused stock0 VM/native each 6/6 on b7c9 primary compiler.

## AVI RGB24（开发阶段）

`Av.EncodeAviRgb24(frames, width, height, fpsNumerator, fpsDenominator, matteRgb, maxOutputBytes)`
接收连续自顶向下 RGBA8 帧，必须明确指定 RGB 底色，返回 `AviEncoded.Ok/Error/Data`。
输出为经典单视频流 RIFF AVI 1.0，BGR24 自底向上、每行对齐补零、`idx1` 索引和有理数恒定帧率。
分配前检查尺寸、帧长度、帧率、字节率和调用方输出上限，失败返回空字节。
暂不支持透明视频、压缩编码、音频、OpenDML、VFR、MOV、WebM、流式/大型文件写入；文件由调用方保存。
3×2 定向 Wang VM 测试已通过预发布编译器，独立播放器和旧正式编译器兼容性由手动 ARM64
`avi-interop.yml` 验证；未实际通过前不宣称播放器兼容。FFmpeg 仅用于测试，不是运行依赖。
