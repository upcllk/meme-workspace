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

### 实测三条铁律
1. **防脸部漂移**：不要把 `denoise=0.70` 的上一轮尾帧链式传给下一段（会逐段漂出胡须、金纹裂痕、漫画风）；每段**直接锚定原始干净首帧** + 二采 **`denoise=0.35`**。
2. **精准对口型**：把配音按 `175 / 24 = 7.29s` 切段为 44.1 kHz 立体声 WAV 放入 `input/`，接 `LoadAudio` → `MieTelaRef2VAReferences.source_audio`（已实测口型与中文低语/吹气精准同步）。
3. **帧数对齐**：H3 时间网格为 `17n + 5`（24 fps），`175` 帧 = `7.29s`。

## 4. 音频与混音避坑
- **Fish Audio `s3-pro-free`**：不支持自定义 `--speed`（会报 HTTP 400）。需放慢时可精简文本 + 加 `[long-break]` / `[extremely slow]`，或后期调速。
- **本机无 `ffmpeg` 时用 PyAV**：`av` 在 `.venv` 中可用；编码音视频时必须显式设置 `vf.time_base = Fraction(1, fps)` 与 `rf.time_base = Fraction(1, 44100)`，否则 `out.mux()` 会报 `Invalid argument (22)`。
- **视频归档**：仓库 `.gitignore` 已忽略 `*.mp4` / `*.mov` / `*.webm` / `*.mkv` / `*.avi`，仅提交图片与 Markdown 元数据。
