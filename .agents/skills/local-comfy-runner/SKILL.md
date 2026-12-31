---
name: local-comfy-runner
description: 本机 ComfyUI 出图（qwen_image_2.1_turbo）与 Tela H3 视频/对口型（source_audio）的极简实操手册与避坑清单。做单镜、抽象短视频、角色设定图、ASMR 对口型时直接用；不做强叙事说教（多镜头剧情片与 Blender 动作参考见 comfy-director-project）。
---

# 本机 ComfyUI / Tela H3 极简实操手册

## 1. 环境定位与启动（避开硬编码）
- 从 `%APPDATA%/Comfy Desktop/installations.json` 匹配实例 `installPath` 与 `id`。
- 必须用实例目录下的 `.venv/Scripts/python.exe`（不要用外层 `standalone-env/`）。
- 启动时追加 `--extra-model-paths-config "%APPDATA%/Comfy Desktop/instance-model-paths/<实例ID>.yaml"`，否则共享模型/LoRA 列表为空。
- **端口坑**：Windows 上 `8188` 可能报 `WinError 10013`（保留端口段），改用 `18188`。

## 2. 本机快速出图 / 参考图锁脸（`qwen_image_2.1_turbo`）
- 模型三件套：
  - `UNETLoader`: `qwen_image_2.1_turbo_int8_convrot.safetensors`
  - `CLIPLoader`: `qwen3vl_8b_int8_convrot.safetensors`（`type: qwen_image`）
  - `VAELoader`: `qwen_image_2.1_vae_bf16.safetensors`
- 节点要点：
  - `ManualSigmas`: `1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0`（8 步，RTX 4070 Ti 约 **10–12s/张**）
  - `CFGGuider`: `cfg = 1`
  - 锁脸/换装：把参考图拷入 `ComfyUI/input/`，接 `LoadImage` → `TextEncodeQwenImage21.images.image_1`。
  - 纯文生图：不连 `images.image_1`，`TextEncodeQwenImage21` 自动输出 `[1, 64, h//16, w//16]` 空 latent。

## 3. 本机 Tela H3 视频（两档策略 + 防漂移 + 对口型）

提交前先从 `/object_info/MieTelaAddLoRA` 与 `/object_info/LatentUpscaleModelLoader` 核对 LoRA 和 3D 放大权重已加载。

### 纠结“一采 vs 二采”？按用途选两档
| 档位 | 分辨率 | 流程 | 耗时（175 帧 / 7.29s，4070 Ti） | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **预览/对口型试片** | `480×640`（竖）/ `864×480`（横） | 只跑 **一采** `Ref2VA Turbo 8步` | 约 **1.5–2 分钟** | 验动作、构图、口型同步 |
| **定稿高清** | `704×960`（竖）/ `1248×704`（横） | 一采 → 3D 潜空间放大 → **二采 `FL2VA Turbo 8步`（`denoise=0.35`）** | 约 **4 分钟（竖）/ 5.5 分钟（横）** | 最终出片 |

> 不建议跳过一采直接单采高清：12GB 显存计算量翻倍以上，更慢且易爆显存。

### 实测四条铁律
1. **防脸部漂移**：不要把 `denoise=0.70` 的上一轮尾帧链式传给下一段（会逐段漂出胡须、金纹裂痕、漫画风）；每段**直接锚定原始干净首帧** + 二采 **`denoise=0.35`**（无对口型时）。
2. **对口型二采防平滑（`denoise=0.20`）**：对口型镜头若用 `FL2VA` 二采 **`denoise=0.35`** 且 prompt 只写 `gentle smile` 等闭嘴情绪词，会把一采原本精准的张嘴口型平滑成抿嘴笑。必须将二采降至 **`denoise=0.20`**，并在 prompt 中明确写入 `actively speaking, clear mouth opening and closing shapes in exact lip-sync with source_audio`。
3. **两段接力二采防接缝跳变**：一采 `seg2` 锁 `seg1` 尾帧后，若二采把两段分别独立跑 `FL2VA`，接缝处容易出现瞳孔高光/色温微跳变。应在二采时把 `seg1` 二采尾帧喂给 `seg2` 的 `first_frame` 锁住，或后期对 `seg2` 做均值/标准差色温对齐 + 8 帧（`0.33s`）smoothstep 交叉融接。
4. **精准对口型与帧数对齐**：把配音按 `175 / 24 = 7.29s` 切段为 44.1 kHz 立体声 WAV 放入 `input/`，接 `LoadAudio` → `MieTelaRef2VAReferences.source_audio`（已实测口型与中文低语/吹气精准同步）。H3 时间网格为 `17n + 5`（24 fps），`175` 帧 = `7.29s`。

## 4. 音频与混音避坑
- **Fish Audio `s3-pro-free`**：不支持自定义 `--speed`（会报 HTTP 400）。需放慢时可精简文本 + 加 `[long-break]` / `[extremely slow]`，或后期调速。
- **本机无 `ffmpeg` 时用 PyAV**：`av` 在 `.venv` 中可用；编码音视频时必须显式设置 `vf.time_base = Fraction(1, fps)` 与 `rf.time_base = Fraction(1, 44100)`，否则 `out.mux()` 会报 `Invalid argument (22)`。
- **视频归档**：仓库 `.gitignore` 已忽略 `*.mp4` / `*.mov` / `*.webm` / `*.mkv` / `*.avi`，仅提交图片与 Markdown 元数据。

## 5. 长视频动作复刻与后期实测经验（四小天鹅 / 芭蕾沉淀）
1. **严格连续接力**：不要拿 2 段不相邻切片循环/倒放拼整首歌。必须按原片连续时间轴切片提取黑底白线轮廓（`reference_video`）→ `lock_first_frame` 接上一段实际尾帧（拼接时剔除接缝重复的第 0 帧）→ `ref_image_1` 全程固定锚定最初的干净首帧防漂移。
2. **多人换角先验首帧**：用 `qwen_image_2.1_turbo` 把原片多人替换成目标角色后，**必须先验收首帧图**再提交视频渲染；大远景群演多时容易漏替换。
3. **快节奏舞蹈提示词**：禁用 `slow-motion` / `glides serenely` 等慢词，明确写 `NO slow motion`、`real-time full-speed`、`rapid`、`brisk`，并只写 2–3 个清晰连贯动作（如落地蹲→两圈旋转→滑步跃起）。
4. **`LoadVideo` 输出过滤**：ComfyUI `/history` 中 `LoadVideo` 节点也会把 `type: "input"` 的参考视频放进 `outputs`；下载成片必须精确读取 `SaveVideo` 节点 ID，不要遍历全量 `outputs`。
5. **暗场无损提亮**：无需重跑 AI，用 PyAV + NumPy 对每帧套 Gamma LUT（`np.clip(np.power(x, 0.72) * 1.12 + 0.03, 0, 1)`），抬暗部与中间调同时保住白衣高光不过曝。
6. **起唱对齐与音量**：先听/测音频包络定位人声起唱点（如前奏过长直接裁到起唱前 `0.2s` 并加 `0.08s` 微淡入防爆音）；ASMR 气声干声偏轻时可无损放大 `2x–3.5x`（核对峰值 `< 0.96` 零削波）。
7. **跨曲目卡点（DP Beat-Lock）**：参考舞蹈与目标配乐 BPM 不同时，用动态规划节拍追踪分别提取原舞音频与目标配乐拍点，先裁掉视频开头静止站姿帧，再逐拍 1:1 分段重映射（例如 `98 BPM → 140 BPM`，均速约 `1.43x`），并在目标曲静默停顿/尾吼处接谢幕或高潮跳切。
8. **清除参考视频中的多余群演**：若原片两侧有伴舞/路人入画，务必在送入 `reference_video` 前将轮廓视频左右边缘置黑（远景拉远镜头先按主体居中放大裁切再提轮廓）；对已渲染片里的最外侧小露边，可采样内侧深色背景柱渐变柔化擦除。

## 6. 本机三档换角/视频模型选型速查（`RTX 4070 Ti 12 GB`）

| 需求 | 选用模型 | 实测速度（`480p` 单镜） |
| :--- | :--- | :--- |
| **原生 720p 对口型/二次元表演** | **`LTX-2.5 22B distilled INT8`** | **`~2.2 分钟`**（`1280×704`, 193 帧 / `8.04s`） |
| 创作新场景、多人群舞、快出预览 | **`MiniMax-H3 Ref2VA`**（Tela） | **`~1.3 分钟`** |
| 单人灵动独舞、微表情、不在意远处行人严格复刻 | **`WanAnimate2`**（`ref_str=0.85`） | **`~5 分钟`** |
| 电影级实景换人（车流/行人/运镜/调色 1:1 保留） | **`MoCha 14B`**（`WanVideoWrapper`） | **`~5.3 分钟`**（`sageattn`, 4 步） / `~15 分钟`（`sdpa`, 6 步） |

> 避坑：本机 `WanAnimateToVideo` v1 + `Wan2_2-Animate-14B_fp8_scaled_e4m3fn_KJ_v2` 的 `background_video` 模式会把掩码内输入像素（原女孩/灰/黑/虚化补洞）硬拷贝回画面，实景换人优先直接上 `MoCha 14B`。详情见 `docs/issues/2026-12-26-wananimate-换角灵动感与背景动态实测.md`。

## 7. `LTX-2.5 22B` 原生 720p 音频驱动对口型配方（实测 2m12s）
- 模型组件：`UNETLoader`（`LTX25\ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors`）、`CLIPLoader`（`gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`, `type: ltxv`）、`VAELoader`（`ltx-2.5-video-vae-bf16.safetensors` / `ltx-2.5-audio-vae-bf16.safetensors`）。
- 推荐参数：`1280×704`（32 倍数），帧数 `8n+1`（如 `193` 帧 = `8.04s`），`8` 步 `euler` + `CFGGuider(cfg=1.0)` + `LTXVScheduler`。
- **四个必踩避坑点**：
  1. **必须用 `VAEDecodeTiled`**（`tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8`）：193 帧普通 `VAEDecode` 会在 12 GB 显存下打满抖动卡死，切分块后全程只要 `~54s`（480p）/ `~132s`（720p）。
  2. **不要接 `LTXVAudioVideoMask` 或 `LTXVReferenceAudio`**：会覆盖 `LTXVImgToVideoInplace` 的首帧锁定掩码，导致人物/背景完全失锁漂成纯文生视频。
  3. **正确锁干声写法**：`LTXVImgToVideoInplace(strength=1.0, bypass=False)` 直接连 `LTXVConcatAVLatent.video_latent`；音频走 `LTXVAudioVAEEncode` → `SetLatentNoiseMask`（接 `SolidMask(0.0)`）→ `LTXVConcatAVLatent.audio_latent`，`CreateVideo` 直接复用原始干声 WAV。
  4. **prompt 严禁写引号台词正文**：`Gemma 4 12B` 会把引号内的中文烧成底部乱码字幕；音频驱动模式下只描述角色表情、口型张合、情绪与动作，即可得到零字幕纯净画面。
