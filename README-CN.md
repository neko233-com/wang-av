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

Current canonical source entry `src/Av.wang`; exact v3 lock ByteCodec e5fda831 and WangJson773cb30a, normal named-source installation. Focused stock0 VM/native each 6/6 on b7c9 primary compiler.

## AVI RGB24（开发阶段）

`Av.EncodeAviRgb24(frames, width, height, fpsNumerator, fpsDenominator, matteRgb, maxOutputBytes)`
接收连续自顶向下 RGBA8 帧，必须明确指定 RGB 底色，返回 `AviEncoded.Ok/Error/Data`。
输出为经典单视频流 RIFF AVI 1.0，BGR24 自底向上、每行对齐补零、`idx1` 索引和有理数恒定帧率。
分配前检查尺寸、帧长度、帧率、字节率和调用方输出上限，失败返回空字节。
暂不支持透明视频、压缩编码、音频、OpenDML、VFR、MOV、WebM、流式/大型文件写入；文件由调用方保存。
3×2 定向 Wang VM 测试在预发布编译器上 2/2 通过。[公开 ARM64 实测](https://github.com/neko233-com/wang-av/actions/runs/52719885388)
用独立 FFprobe/FFmpeg 解码真实 Wang 生成的 376 字节 AVI，三帧 RGB 逐像素一致，
时间戳 0、1001/30000、2002/30000 秒，总时长 1001/10000 秒。
正式 1.0.10 ARM64 编译器下载包、校验和、架构及版本验证通过，但源码检查因旧编译器不识别
Binary 及 ByteCodec 冷缓存缺失而失败；不宣称旧版兼容。7×5 实际生成和当前正式编译器验证
等待 1.0.11 发布，届时仅物化现有精确锁定依赖，不更新依赖 pin，并校验锁文件字节不变。
FFmpeg 仅用于测试，不是运行依赖。

## 原始 QuickTime MOV 导出

`Av.EncodeMovArgb32(frames,width,height,fpsNumerator,fpsDenominator,matteRgb,maxOutputBytes)`
接受逐帧自顶向下直通 RGBA8、正有理帧率、显式 0xRRGGBB 背景色与输出预算，
返回 Ok/Error/Data、尺寸、帧数和帧率。生成真实 QuickTime 原始视频轨，
包含完整样本表、精确有理时间轴和合成背景后的不透明 ARGB32 像素。
分配输出前检查尺寸、帧长度、时长和预算。无音轨，不宣称 H.264/HEVC/VP8
或其他压缩编码。纯 Wang，不依赖外部运行时编解码器或 C 工具链，要求 Wang 1.0.11。
见 [验证记录](docs/MovVerification.md)。


## 预编码 VP8 帧 WebM 封装

Av.MuxWebmVp8Intra(packets,width,height,fpsNumerator,fpsDenominator,maxOutputBytes,maxClusterBytes)
只接受真实可见 VP8 帧内编码的压缩包。检查帧头与明确预算后分配输出，生成有限
EBML Segment、完整 Cue/SeekHead、每关键帧独立 Cluster，按有理帧率绝对时间边界
最近毫秒取整，并记录相邻时长。无音轨、无 RGBA 转换、不是 VP8 编码器，不支持
VP9/AV1/帧间编码，不验证全部熵编码。调用方必须提供真实压缩帧；运行时无外部
编解码器和系统工具链。见 [实际验证](docs/WebmVerification.md)。

## VP8 DC-only 原生编码源码阶段

`Av.EncodeVp8KeyframeDcYuv420` 将有明确边界的 8 位 I420 帧编码为真实独立 VP8 可见关键帧；仅 DC 残差，不支持 AC、帧间预测和环路滤波，不能视为实用全功能编码器。官方 Wang 1.0.11 Mac ARM64 的小样本测试与独立解码逐字节一致；FFmpeg 仅为开发验证工具，不是运行依赖。详见 [API、范围、验证及规范来源](docs/Vp8Dc.md)。原 v0.4.0 标签仍仅支持预编码 VP8 的 WebM 封装。

## HLS 清单源码阶段

`Av.ParseHls` 支持有明确边界的主清单和媒体清单解析、整型微秒时间轴、序号/不连续标记/字节范围/init map，以及按明确支持的编解码器和带宽选择变体。仅解析数据，不隐式请求 URI，不宣称 DRM/加密、实时自适应测量或完整播放。见 [范围与验证](docs/Hls.md) 和 [能力矩阵](docs/MediaCapabilities.md)。 当前开发源码新增[纯媒体清单游标](docs/HlsCursor.md)，独立元数据租约，滑动窗口、字节范围/map、不连续序号、重试/截止时间、显式向前重启及 ENDLIST 确认；受影响7项三种执行模式实际通过。不代表获取媒体或编解码/播放。

## VP8 独立关键帧 (DC + AC)

源码新增有界纯 Wang I420 关键帧编码，实际独立解码验证三个 32×32 合成样本。并非完整帧间编码器或解码器，不依赖外部运行时。详见 [范围与实测](docs/Vp8Ac.md)。

## ISO BMFF 增量盒结构

有界逐块解析 MP4/MOV 顶层盒头及数据区间，64 位位置，无媒体数据复制/保留；本阶段不包含样本解复用。详见 [范围](docs/IsoBmffStream.md)。

## fMP4 样本元数据

有界单轨单 run 解析，精确偏移、DTS/PTS、采样时长；实际独立分片 MP4 样本长度和时间戳比较通过。尚不包含完整媒体流解复用或音视频解码。详见 [范围与实测](docs/Fmp4Fragment.md)。

## 独立流媒体传输子包

[`streaming/`](streaming/README.md) 采用精确 WangHttp 锁、显式单调时钟和非阻塞有界 HTTP 分片读取。真实本机独立对端八项验证通过，暂不代表 HTTPS 或完整 HLS 播放。

## MJPEG AVI（开发源码）

`Av.MuxAviMjpeg` 接收实际基线 JPEG 包并封装为有理数恒定帧率的经典 AVI 1.0 单视频流；限制输出大小及 JPEG 结构，不是 JPEG 熵解码器，不含音频或外部运行时转码工具。独立像素及时序证据见 [MJPEG AVI](docs/MjpegAvi.md)。

`Av.MuxAviMjpegPcm16` 增加精确 PCM16LE 单/双声道音轨封装，按有理数帧边界分配样本，不自动重采样或丢弃音频；见 [范围](docs/MjpegPcmAvi.md)。

## 0.5.0 源码范围

根包新增有界 VP8 可见关键帧（DC/DC+AC）、HLS 清单解析、ISO BMFF 顶层分块、单轨单 run fMP4 样本元数据、MJPEG AVI 与显式 PCM16LE 音轨封装。不是通用解码器、帧间编码器或完整 HLS/RTMP 播放/推流客户端。独立 `streaming/` 包仍为 0.1.0，不与根包版本捆绑。原 v0.4.0 标签不变。

## VP8 限定关键帧解码（开发源码）

真实纯 Wang 熵解码及 I420 重建，限定已有可见独立 B_DC/UV_DC DC+AC 关键帧；五个原始合成包与独立 FFmpeg 开发验证逐字节一致。严格边界和不支持模式拒绝，不是通用 VP8 解码器、不含帧间预测或滤波。详见 [范围](docs/Vp8Decode.md)。原 v0.5.0 标签不含此解码器。

## 增量 fMP4 样本提取（开发源码）

`Av.CreateFmp4SampleDemux` 支持有界独立单 moof/mdat、单轨单 run 片段，固定样本缓冲区和单个待取样本，不保留完整 mdat。偏移与时序保持原始轨道刻度，明确 Finish/Cancel；已提取前缀不代表片段完整。实际受影响测试 10×3，独立双样本字节及时间校验通过。非通用 MP4 解码或完整播放器；详见 [范围](docs/Fmp4SampleDemux.md)。历史 v0.5.0 不包含此功能。

## 根模块 0.6.0 稳定版

新增已经独立校验的受限 VP8 关键帧解码和单 run fMP4 增量样本提取。实际严格检查零诊断 306/14、三个执行模式各37项及独立安装消费者各1项全部通过。[稳定源码标签 v0.6.0](https://github.com/neko233-com/wang-av/releases/tag/v0.6.0) 与已测试分支源码完全一致；未在打标签后重复运行。 可选流媒体模块保持独立版本和锁。不是通用 VP8/MP4 解码或外部运行时依赖。

## 有界有限 WebM 样本提取（开发源码）

`Av.CreateWebmDemux` 支持当前 Wang WebM 封装器的精确有限单轨 VP8 布局，逐样本提取，校验 Cues/偏移、有符号相对时间、明确时长和元素范围，固定缓冲、取消/完整 Finish。实际受影响测试4×3及独立三样本字节与时序一致。非通用 WebM 或编解码器；历史 v0.6.0 不包含此功能。

## 有界有限 EBML 增量结构读取（开发源码）

`Av.CreateEbmlReader` 提供元素头、调用者缓冲区叶子跨度和明确父元素结束事件，校验规范 ID、有限 VINT、父范围和深度/数量上限，不保留载荷，不宣称媒体解码。受影响测试5×3通过。

## 独立有限 WebM VP8 SimpleBlock 提取（开发源码）

单 VP8 视频轨、可见关键帧、有符号相对 PTS、明确时基和可选轨道默认时长。有限元素与有界样本缓冲，实际2×3及独立外部封装三样本字节/PTS一致；不宣称未知长度、交织、多轨、通用解码或播放器。

## 显式 RGBA8 到 I420（开发源码）

有界偶数宽高、紧密 RGBA8 直通 alpha 与调用者指定底色，明确 BT.601 有限范围整数转换、每 2×2 色度一次舍入，分离平面。实际2×3及七项独立整数参考一致；非完整色彩管理、显示或编码性能结论。

## 根模块 0.7.0 稳定版

新增有限 WebM 样本提取、有限嵌套 EBML、独立 VP8 SimpleBlock 提取及显式 RGBA8→I420 BT.601 有限范围整数转换。实际严格检查零诊断372/19、三种执行模式各46项全部通过；独立安装消费者严格检查375/20、各模式1项通过。[稳定源码 v0.7.0](https://github.com/neko233-com/wang-av/releases/tag/v0.7.0) 与已测试分支源码完全一致，未在打标签后重复执行。 非通用视频解码、直播兼容或完整色彩管理。

## 显式 I420 到 RGBA8（开发源码）

`Av.I420ToRgba8Bt601Limited` 使用明确的 BT.601 有限范围整数矩阵、2×2 最近邻色度复用、变换后裁剪（不提前裁剪输入）、全不透明 alpha255，严格限制偶数宽高、输入长度及输出容量。原正向2项与逆向2项三种执行模式全部实际通过，另有7项独立整数参考。不是通用解码器、显示色彩管理或 alpha 恢复。[范围](docs/I420Inverse.md)。稳定 AV0.7 不含此后续逆向源码。

## 有限 WebM 受限 VP8 定时播放（开发源码）

`Av.CreateWebmVp8Playback` 复用有限单视频轨 SimpleBlock 读取、受限 VP8 解码、I420 到不透明 RGBA8。显式调用方单调纳秒时钟及首帧 PTS 锚定，检查溢出、单个待取包、提前等待、背压、取消和完整结束。实际三个 Wang 编码包经独立开发验证封装及解码，RGBA 和时间戳一致；受影响4项三种模式全通过。原通用 VP8 包仍明确拒绝。不是通用 WebM/VP8 播放器、音频、渲染或物理显示验证。[范围](docs/WebmPlayback.md)。

## 有限 EBML 检查写入原语（开发源码）

`Av.FiniteEbmlElementSize`、`WriteFiniteEbmlHeader`、`WriteFiniteEbmlUInt`、`WriteFiniteEbmlBinary` 复用单一写入实现，规范 ID、最短有限长度，写入前检查完整元素容量，拒绝不产生部分写入；调用方持有独占输出及独立输入，无分配、无 I/O。原视频 WebM 1551B 封装逐字节完全一致；受影响14项三种模式实际全通过。[范围](docs/EbmlWrite.md)。不是通用 Matroska 或音频轨道封装。

## 根包 0.8.0 候选版本

本阶段包含显式 I420→不透明 RGBA8、受限 VP8 有限 WebM 定时播放、共享有限 EBML 检查写入（原视频封装字节完全一致）、以及只读 `Av.VisibleVp8Envelope`（仅检查可见 VP8 包外层，不验证熵编码）。旧 v0.7.0 与独立 streaming/native 标签保持不变。官方 Wang1.0.11 Mac ARM64 CWANG=0 严格检查401/21零诊断，19文件53项三种模式实际全部通过，无跳过/不支持；[全量凭证](docs/Av080AggregateReceipt.json)。稳定发布仍须独立精确标签安装验证，不宣称音频轨封装或通用视频解码/播放器、物理显示或直播。

稳定 [v0.8.0](https://github.com/neko233-com/wang-av/releases/tag/v0.8.0)，精确提交 b7d257da5779e44ad2a18d6fe28a016d4bc820ac；在打标签之后实际独立安装该标签，严格检查405/22零诊断，三种执行模式各1项通过及真实 marker，精确三代 Git 依赖。[独立验证](examples/installed-v080/README.md)。原 v0.7.0 和 streaming/secure 标签不改动，无新音频轨封装、通用解码/播放器或实际设备声明。

## 可选独立 VP8 + 调用方预编码 Opus 有限 WebM 封装（开发源码）

独立 [avmux](avmux/README.md) 使用稳定 AV0.8 与 Audio0.9，不改变根包依赖。明确 mapping0、preSkip、尾部裁剪及音视频精确40ms对齐，共享有限 EBML 检查写入与 Opus 包结构验证。实际3项三种模式全通过，独立解码真实956B WebM 的视频与 PCM 精确一致。不宣称 PCM→Opus 编码、通用解码/播放器/跳转、RTMP 音频或直播。稳定 [avmux-v0.1.0](https://github.com/neko233-com/wang-av/releases/tag/avmux-v0.1.0)，精确52b9e81a，独立实际安装标签，严格755/42零诊断，三种模式各1项通过及真实 marker（[独立示例](avmux/examples/installed-v010/README.md)）；avmux 发布时根包 Latest AV0.8 不变。

### 开发源码：单轨 fMP4 初始化元数据

[ParseFmp4Init 与 ExactFmp4DurationUs](docs/Fmp4Init.md) 仅处理有界、单轨、自包含、空样本表的 init 元数据，提取明确声明的 timescale、track/样本条目标识及无舍入整数微秒时长。受影响13项三种模式实际通过，独立真实 HLS 合成视频 map→两样本 tick→1s，另验证静音 AAC init 元数据（非编解码）。不宣称通用 moov、解码、DRM；稳定 AV0.8 不变。

### 开发源码：同一 init 的 HLS fMP4 顺序轨道时钟

[CreateFmp4TrackTimeline](docs/Fmp4TrackTimeline.md) 复用唯一 init 与增量片段解析，精确清单 map、字节范围、序号/attempt，同轨 DTS==PTS，精确整型微秒时长。PrepareFinish 只验证；调用方显式唯一 Ack，检查实际 LastAck 回执后 CommitPrepared。失败前缀必须丢弃、不得推断进度，不宣称跨 owner 原子事务。受影响24项三种模式实际通过，独立真实连续两片合成不透明 fMP4 且第二片重试，精确2秒。不代表网络、编解码、重排、DRM 或通用播放，稳定 AV0.8 不变。

## 根包 0.9.0 候选版本

统一新增范围：有界 HLS 媒体清单游标、单轨自包含空样本表 fMP4 init 元数据/明确不透明样本条目标识、无舍入整型时长换算、同一 init 的顺序片段轨道时钟。PrepareFinish 后由调用方执行唯一 Cursor.Ack，再检查实际 LastAck 回执 CommitPrepared；失败前缀必须丢弃，不宣称跨 owner 原子事务。可选 Streaming0.3 本地 HLS map/range/样本验证另行保留，非根包传输能力。实际官方 Wang1.0.11 CWANG=0 Mac ARM64 严格467/24零诊断，22文件64项，三种执行模式共192次全部通过，原精确根依赖锁不变。[聚合回执](docs/Av090AggregateReceipt.json)。独立实际安装不可变新标签的代表性验证通过后才发布；原稳定 AV0.8 与 AVMux0.1/streaming/secure 标签及依赖锁不改动。无通用 HLS/MP4、编解码、重排帧、DRM、设备或外部直播声明，开发独立样本验证工具非运行时依赖。

稳定 [v0.9.0](https://github.com/neko233-com/wang-av/releases/tag/v0.9.0)，精确提交 `a2b4a19453da71dc7c1783e871e22db100ddb17a`，打标签后实际独立安装，严格469/25零诊断，代表性用例三种模式各1项与真实 marker 全部通过；精确官方锁与69个根包文件实际校验。[独立安装示例](examples/installed-v090/README.md)。原 AV0.8 和各独立组件标签及依赖锁保持不变。

## 开发源码：有限 MPEG-2 TS 对齐包元数据

`Av.CreateMpegTsReader` 严格处理188字节对齐包、当前单 program PAT/PMT 与 CRC、continuity、已声明 ES 的 PES 长度及原始 PCR/PTS/DTS，单个待取标量回执、有界包缓存、Finish/Cancel。独立合成12包2256B，独立及根包受影响3项三种执行模式实际全绿。不宣称 ES 负载组装、编解码、重同步、加密/版本切换、时钟回绕、通用 TS/HLS 或外部运行时。[范围](docs/MpegTs.md)，稳定 AV0.9 不变。

同一 TS reader 新增显式 `PendingPesData` / `TakePesData`：已验证 ES 的单包 PES payload span（≤184B）、准确 PES 内字节偏移，保留原始 packet/PCR/PTS/DTS 元数据；与标量 Take 互斥，支持零字节首 span 和取消。原3+新3 三种模式实测全通过，独立7段不透明字节验证。不宣称整 PES/访问单元组装、编解码、时间推断或通用 TS/HLS。[范围](docs/MpegTsSpan.md)。

### 独立真实合成 TS 不透明负载验证

独立生成两帧16×16 MPEG2 视频（无音频、无用户内容）的实际1880B/10包 TS。首次外部工具自动探测误判 MPEG PS；保留失败并仅在完全相同字节上显式 `-f mpegts` 一次修正。独立复制539B不透明 ES，两个 PES259/280，90kHz原始 PTS180000/225000、DTS135000/180000，四段157/102/157/123字节哈希。Wang直接1项三种模式严格87/4实际全部匹配，不宣称 MPEG2 编解码、通用 TS/HLS 或运行时 FFmpeg。[回执](docs/MpegTsRealInteropReceipt.json)。

## 根包 0.10.0 候选

两项精确能力：有界严格188对齐单 program TS 元数据与已声明 ES 的逐包 PES 脱离负载 span。官方 Wang1.0.11 Mac ARM64 CWANG=0 严格504/25零诊断，24文件70项三种模式实际210次全绿，精确根依赖锁不变。[聚合回执](docs/Av0100AggregateReceipt.json)。独立不可变标签安装通过后才正式发布。原 AV0.9 和各独立组件标签/依赖锁不变，无通用 TS/HLS、编解码、传输或设备声明。

稳定 [v0.10.0](https://github.com/neko233-com/wang-av/releases/tag/v0.10.0)，精确提交 `9195647171fc667367d7c1f0432f5816644e8284`。实际独立安装不可变标签（打标签后），严格508/27零诊断、代表性真实微型合成 TS 不透明 span 与原始时钟三种模式各1项及 marker 全部通过，官方锁与74个根包文件精确校验。[独立示例](examples/installed-v0100/README.md)。原 AV0.9 与独立组件标签/依赖锁不变。

## 开发源码：HLS 独立 TS segment owner

`Av.CreateHlsTsSegment` 绑定明确选择的 URI/范围/epoch/序号/attempt 与实际有界188对齐 body 长度，拒绝 EXT-X-MAP；每独立 segment/重试使用唯一 TS parser 的新 owner，逐包暂定元数据或脱离 PES span，准确 PrepareFinish 后调用方执行唯一 Ack，再验证实际 LastAck 回执 CommitPrepared。失败前缀丢弃，精确重试；仅清单 EXTINF 时间，并非媒体时长校验，无跨 segment CC/PTS、编解码、传输、ES 组装或跨 owner 原子事务声明。独立4×3和根包受影响14×3实际全绿，稳定 AV0.10 不变。[范围](docs/HlsTsSegment.md)。

### 严格原始 AAC-LC 分帧（开发版）

`Av.ParseAacLcConfig` 与 `Av.NewAacLcAdtsReader` 新增严格两字节 AAC-LC ASC、44.1/48 kHz 索引采样率、单/双声道、GA flags0、MPEG-4 无 CRC 单 raw block ADTS；有限单帧等待及脱离的 opaque access unit，准确 1024 样本时钟。共用旧版采样率/头部解析，原有 hex 的扩展对象类型、显式采样率及多 raw block 语义保留。独立4×3，根包旧6+新5三种模式实际全绿；稳定 AV0.10 不变。不宣称重同步、PCM 编解码、传输或直播。[范围与回执](docs/AacLcFraming.md)。

## 根包 0.11.0 稳定版本

Wang1.0.11 CWANG=0 Apple ARM64 本次实际全量验收：strict577 函数/29 模块零诊断，29 个测试文件、Source/WBC/native 各87项（261次，无失败、跳过或不支持），官方依赖锁未改变。[全量实际凭证](docs/Av0110AggregateReceipt.json)。较0.10新增四项明确范围：选定 HLS 独立 TS 分段长度和调用方 Ack 凭证；严格 AAC-LC 原始 ASC/ADTS 不透明访问单元；High4.1 AVC 配置和 AVCC4 NAL 帧范围；经典 AVC/AAC FLV 消息体及检查后的 CTS/采样时钟。不包括 FLV 外层封装、RTMP/传输、编码/解码、Steam 或直播验收。可选真实 AAC 外部差异仍保留为未通过的观察，不构成兼容证明。稳定 [v0.11.0](https://github.com/neko233-com/wang-av/releases/tag/v0.11.0)，精确提交 `3e80a9b53e60cf8a69da125154f733bb8a2046e4`；实际打标签后独立安装，strict586/32 零诊断、代表性用例各1项三种模式及 marker 全部通过，92个文件和3个干净精确 Git generation 校验。首次冷缓存缺少传递依赖、测试 HLS 未声明小数版本的拒绝均保留，分别只做一次精确修正，无产品/锁变化。[独立安装示例](examples/installed-v0110/README.md)。原 AV0.10 与独立组件标签/锁不变。


### 开发源码：有限经典 AVC/AAC MP4 片段

`Av.EncodeMp4AvcAac` 复用严格 High4.1 全 IDR AVCC4 与 AAC-LC 48k ADTS 帧检验，调用方指定尺寸，共同 48000 刻度精确等时长、固定视频 DTS==PTS。有界独立输出≤64MiB；不包括编解码、帧重排、剪裁/edit list、分片封装、流式写入、通用格式或 Steam 验收。实际受影响 9×3，通过独立 Source/native 2414B 及开发测试专用合成样本 I4201728/PCM10240 字节相等和精确时间戳校验。旧 MOV 不变。[范围和凭证](docs/Mp4ClassicMux.md)。


## 根包 AV0.12 稳定版

官方 Wang1.0.11 CWANG=0 Apple ARM64 实际 strict587/30 零诊断，30 文件90项，Source/WBC/native 共270次全部通过，无失败、跳过或不支持；根依赖锁不变。仅新增有限自包含、调用方提供全 IDR AVC AVCC4 与 AAC-LC48k MP4，精确共同刻度时长，不支持重排/剪裁。先前独立合成样本2414B Source/native 相同及开发工具专用完整 I420/PCM 字节校验，不代表运行时编解码、通用 MP4 或 Steam。[聚合凭证](docs/Av0120AggregateReceipt.json)。稳定 [v0.12.0](https://github.com/neko233-com/wang-av/releases/tag/v0.12.0) 精确提交 `86b5a8c6a21f07311cf01b2c6931386cd70cdb9c`；独立官方 canonical v3 标签安装实际 strict595/33、各1项三种模式及 marker 全绿，97 个精确文件、3 个干净 generation。首次普通 get 拒绝及误用 legacy v2 安装均保留且不作验收，后续独立精确 v3 安装成功。[独立安装示例](examples/installed-v0120/README.md)。原0.11、Streaming/Secure 和 AVMux 标签不变。


### 开发源码：显式 MP4 AAC 预填充与末尾余量

`Av.CreateMp4TrimOptions`、`Av.EncodeMp4AvcAacTrimmed` 仅允许调用方显式声明 1024 个 AAC priming 样本与 0..1023 个末尾样本，精确可听/视频等时长、单音轨单位速率 edit 及显式末尾 stts。旧无裁剪输出字节不变。自有同源合成30/32帧实际 Source/native 3281/3351B，开发测试专用独立完整 I420/PCM 与参考逐字节相同，闪光15、瞬态起点24000、峰值24001；旧不可变0.12 不等长无输出实测保留。受影响12×3。不宣称通用延迟/gapless、运行时编解码、设备或 Steam。[范围/凭证](docs/Mp4Trim.md)。


## 根包 AV0.13 稳定版

官方 Wang1.0.11 CWANG=0 Apple ARM64 实际 strict591/30 零诊断，31 文件93项，Source/WBC/native 共279次全部通过，无失败、跳过或不支持；根依赖锁不变。仅新增调用方显式 AAC priming1024、tail0..1023，有限 MP4 单音轨 edit 及最终 stts、可听与视频精确等时长。先前自有同源30/32帧3281/3351B Source/native 相同，独立开发工具完整 I420/PCM 参考与事件/时间戳一致，旧无裁剪字节不变；不宣称通用 priming/gapless/编解码或 Steam。[聚合凭证](docs/Av0130AggregateReceipt.json)。稳定 [v0.13.0](https://github.com/neko233-com/wang-av/releases/tag/v0.13.0) 精确提交 `2a78ec65a96edbffe20f1e4563595e44f9be6944`；独立官方 canonical v3 首次安装实际 strict599/32 零诊断，代表性各1项三种模式及 marker 全绿，101 个精确文件及3个干净 generation。[独立安装示例](examples/installed-v0130/README.md)。原0.12、AVMux/Streaming/Secure 标签不变。

### 有限经典 MP4 已有写入格式检查

`Av.InspectClassicMp4` 仅检查现有有限 MP4 无裁剪和显式 AAC 裁剪写入格式，返回分离配置与有界样本偏移、长度、48k 时钟，不保留原始媒体。每轨单 chunk、连续 mdat 精确覆盖，复用已有 IDR/ASC 检查；拒绝未知盒和一般 MP4。受影响16×3及修正后的公开接口3×3实测通过，保留初次所有权拒绝证据，未重复写入器或解码器验证。[范围与证据](docs/Mp4ClassicInspect.md)。

## 根包 AV0.14 稳定版

官方 Wang1.0.11 CWANG=0 Apple ARM64 strict608/32 零诊断，32 文件96项各 Source/WBC/native，288 次首次实测全部通过，原根依赖锁不变。仅新增现有有限 MP4 写入格式检查，分离 AVC config/ASC 与有界逐样本偏移、长度、48k 时钟，复用原 IDR/ASC 校验，每轨单 chunk、连续 mdat 精确覆盖。原自有2414/3281/3351字节样本逐项结构与 payload SHA 对照通过，拒绝一般外部 MP4 格式，不保留原媒体或声称通用解码。受影响16×3及修正公开接口3×3，初次所有权拒绝保留，原写入器及解码参考未重复。[聚合凭证](docs/Av0140AggregateReceipt.json)。稳定 [v0.14.0](https://github.com/neko233-com/wang-av/releases/tag/v0.14.0) 精确提交 `0b0f2676575aa2a7f0dd9ba2adfd247a2aa75f8a`；独立官方 canonical v3 首次标签安装实测 strict626/34 零诊断，代表项三模式各1及 marker 通过，107 个精确文件与3个干净 generation。[独立安装示例](examples/installed-v0140/README.md)。原根包与可选组件标签不变。


### 显式 PCM24LE AVI 音轨（开发中）

`Av.MuxAviMjpegPcm24Extensible` 复用已有有限 AVI 写入器，保留 PCM16 字节完全一致，新增调用方提供的有符号紧凑 PCM24LE 单/双声道 8–192kHz，WAVEFORMATEXTENSIBLE valid24 及显式声道掩码。Linux 实测11×3，独立完整 RIFF、96k 单声道奇数块与192k 双声道 PCM/RGB 对照一致。无运行时外部编解码、设备采集、隐含位深推断或直播能力。[范围与凭证](docs/MjpegPcm24Avi.md)。根包0.14稳定标签不变。
