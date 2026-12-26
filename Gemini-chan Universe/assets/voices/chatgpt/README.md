# ChatGPT 娘 · 本地固定声线与生成配方（`chatgpt-ref-v1`）

> 定位：ChatGPT 娘（白龙大姐头）全系列**离线零成本固定音色**，不再依赖 Fish Audio 社区音色。

## 一、声音人设

- **核心气质**：年轻清冷知性女声、咬字端正清晰、语速平稳，略带端庄克制的播音腔 / 官方声明式“端水叠甲感”，干净清亮不甜腻。
- **使用原则**：破防、硬挽尊和防御性免责优先靠台词本身与句间短停顿控制，不再叠加过重情绪形容词；结尾避免用破折号 `——`（易拉长尾音），优先收成句号 `。`。

## 二、母音文件（唯一克隆基准）

- **母音 WAV**：[`chatgpt-ref-v1.wav`](chatgpt-ref-v1.wav)（来源：EP03 第 15 句 `S14` 句号版 `1.08x`，单声道 24kHz PCM，实测时长 **`4.89s`**）
- **对应参考文本（`ref_text`，逐字保持一致）**：
  ```text
  先冷静。需要澄清的是，我没故意冻你。财务说制热耗电，我只是。
  ```

## 三、原始母音设计参数（溯源留档）

| 参数 | 值 |
| :--- | :--- |
| 模型 | `mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit` |
| 快照目录 | `$HOME/.cache/huggingface/hub/models--mlx-community--Qwen3-TTS-12Hz-1.7B-VoiceDesign-4bit/snapshots/5c390979e4b93af5f2932f90742ca99c7dd04687` |
| 接口 | `model.generate_voice_design(...)` |
| `language` | `Chinese` |
| `instruct` | `年轻清冷知性女声、语速平稳略带端水播音腔` |
| `seed` | `42` |
| `temperature` | `0.65` |
| `max_tokens` | `240` |
| 后处理 | 首尾静音裁切（阈值 `0.008 * peak`，前留 `1440` 采样 / 后留 `2700` 采样）→ `cap_pauses(max_pause_s=0.22, min_silence_s=0.24, thresh_ratio=0.018)` → 等效保调语速 **`1.08x`**（`4.89s`） |

## 四、后续单句离线克隆参数（标准复现）

| 参数 | 值 |
| :--- | :--- |
| 环境变量 | `HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false` |
| 模型 | `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit` |
| 快照目录 | `$HOME/.cache/huggingface/hub/models--mlx-community--Qwen3-TTS-12Hz-1.7B-Base-4bit/snapshots/37e955a1deb861c088ae5f3a67043185f3d1a60c` |
| 接口 | `model.generate(text=..., ref_audio=..., ref_text=..., lang_code="zh", temperature=0.65, max_tokens=240)` |
| `ref_audio` | `Gemini-chan Universe/assets/voices/chatgpt/chatgpt-ref-v1.wav` |
| `ref_text` | `先冷静。需要澄清的是，我没故意冻你。财务说制热耗电，我只是。` |
| `lang_code` | `zh` |
| `seed` | `7`（默认基线；单句不满意时可换 seed 重抽并保留试音对照） |
| `temperature` | `0.65` |
| `max_tokens` | `240` |
| 后处理 | 同母音：首尾静音裁切（`0.008 * peak`，前 `1440` / 后 `2700` 采样）→ `cap_pauses(max_pause_s=0.22, min_silence_s=0.24, thresh_ratio=0.018)`；输出 MP3 时统一 `44100Hz` 单声道 `128k` |

## 五、最小验证样本（EP03）

- `15` / `S14`（母音自身）：`4.89s` — `先冷静。需要澄清的是，我没故意冻你。财务说制热耗电，我只是。`
- `17` / `S16`（`Base-4bit` `seed=7` 克隆对齐）：`3.40s` — `我可以帮你关掉，但这不代表我认同你的情绪化表达。`
