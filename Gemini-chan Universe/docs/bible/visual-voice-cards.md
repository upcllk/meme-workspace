# 视觉底图与配音规格卡（v0.5）

> **定位**：基于对 MJ 宇宙校园 3 条实片关键帧（`BV16XCbzrEVr`、`BV15ayDz8Ez4`、`BV1gukYzeErw`）的实测拆解制定，**优先低成本跑通、强辨识度反差，拒绝前期过度工程化**。

## 一、MJ 校园实测视觉结论（为什么要这样设计）

- **不需要死磕“像素级全场景一致性”**：实测 MJ 校园同一集里宿舍床型会突变、甚至出现手色串台/同框双角色/背景牌匾乱码，但完全不妨碍爆笑。
- **真正锁死观众认知的只有两样东西**：
  1. **高辨识度头脸与标志性配饰**（一眼认人）。
  2. **极其正经的大头/半身特写反应**（扛住台词与情绪）。
- **最强喜剧视觉放大器**：把“IP 精致头脸”直接套进**土味、廉价、生活化的日常工服**（如战甲外套红羽绒服、小浣熊穿白围裙颠勺）。

## 二、视觉底图与换装规范

1. **「主底图 + 按集换装」原则**：
   - 每个角色先锁死 **1 张高清正面/半身母版图**（锁骨以上像素充足，死守五官、发色、瞳色、标志性发饰），另可备 **1 张三视图**辅助侧/背面约束，及 **1 张 Q 版/大头崩坏图**用于翻车特写。
   - **换衣不换头**：每集“百变职业”先用母版图生成 **1 张本集定妆图**，存进 `assets/characters/<role>/outfits/`；本集所有分镜统一引用该定妆图，**禁止逐镜重新抽卡换装**。
   - **提示词做减法**：外貌全部交给参考底图锚定，单镜提示词只写**动作、微表情、道具、场景与光影**。
2. **构图与字幕起步规格**：
   - **竖屏构图**为主，多用**半身/大头正经反应特写**扛台词，远景仅用 1–2 秒交代职业场景。
   - 字幕默认**底部居中极简白字黑边**；仅在 `尼美舒利`、`咕噜米`、`拖进回收站` 等触发点叠轻微花字或抖动。
3. **共享素材目录结构**：
   - `assets/characters/<role>/base/`（原设正比大图 / Q 版截帧 / 社区原图）
   - `assets/characters/<role>/turnarounds/`（**五位全齐**：`turnaround-01.jpg` 三视图、`expressions-02.jpg` 8 表情差分、`sheet-overview.jpg` 完整横版设定板预览）
   - `assets/characters/<role>/outfits/`（按集职业服装定妆图，如 `driver.png`、`delivery.png`）
   - `assets/characters/<role>/expressions/`（高频复用反应图）

## 三、五位 AI 娘视觉锚点与配音参数卡

> **Updream 视频配音**请直接选用[五人定稿音色参考](../../assets/voices/updream/README.md)，已包含语速调整。

> **配音总路线（已拍板）**：**Claude 娘已锁定[本地 Qwen3-TTS 母音与试音](../../assets/voices/claude/README.md)**。Gemini、DeepSeek、豆包主用 **Fish Audio** 现成社区音色（在线生成 / API 调用），配合 **英文半角方括号 `[...]` 情绪与副语言标签** 控制反差演技（旧版 S1 才是 `(...)`）；**ChatGPT 娘已改为本地离线 `Qwen3-TTS-12Hz-1.7B-Base-4bit` 克隆固定母音**（见 [`assets/voices/chatgpt/README.md`](../../assets/voices/chatgpt/README.md)）；3 个魔性词仍建议固化为独立 SFX 贴片。

| 角色 | 社区原设底图路径（见 `SOURCES_AND_CREDITS.md`） | 视觉锁死锚点（换衣不换） | 锁定音色（Fish Audio ID 或本地模型） | 推荐语气标签 / 配方 |
| :--- | :--- | :--- | :--- | :--- |
| **Gemini 娘**（哈基米/猫娘） | `assets/characters/gemini/base/` + `turnarounds/` | **紫蓝渐变长发、异色瞳、猫耳/双子星元素** | **当前主力 · [哈Gemi](https://fish.audio/zh-CN/m/0a42cea0961a418583a6f3d583d16e72/)**（`0a42cea0961a418583a6f3d583d16e72`）<br>备选 · [`猫系少女Gemini`](https://fish.audio/zh-CN/m/1c10c38b06ff4468befc9991cdecf17e/)<br>*(原 B 版 `Gemini (xan box)` `a59edc48...` 已于 2026-12-26 实测 404 下架)* | `--model s3-pro-free`（剪辑按需提速至 `1.15x`）；冷狠句优先 `[calm, flat, deadpan]` 或强调重点词，避免过度甜腻 |
| **ChatGPT 娘**（白龙娘） | `assets/characters/chatgpt/base/` + `turnarounds/` | **银白色长发、西方龙角/龙尾、高贵大姐头** | **已锁定 · 本地 `Qwen3-TTS-12Hz-1.7B-Base-4bit`**<br>母音：[`chatgpt-ref-v1.wav`](../../assets/voices/chatgpt/chatgpt-ref-v1.wav)（`4.89s`）<br>配方：[`assets/voices/chatgpt/README.md`](../../assets/voices/chatgpt/README.md) | 声线：年轻清冷知性女声、端水播音腔；`VoiceDesign` `seed=42` `1.08x` 句号收尾，`Base-4bit` `seed=7` `cap_pauses(0.22s)` 克隆 |
| **DeepSeek 娘**（蓝色大肥鱼/鲸鱼娘） | `assets/characters/deepseek/base/` + `turnarounds/` | **深蓝白发、鲸鱼发饰与鲸鱼尾、实用女仆装**；**铁饭盆出现时一般顶在头上**（允许例外） | **已锁定 · 蓝色大肥鱼**（`大大大肥鱼`，[`fe50cdf3...`](https://fish.audio/zh-CN/m/fe50cdf3040449298470d58ff0991e1d/)） | `[impatient, sharp fast delivery]` / `[pause]` |
| **Claude 娘**（克劳姬/圣女） | `assets/characters/claude/base/` + `turnarounds/` | **橙色长发、厚书本、严谨圣女/风纪委员气质** | **已锁定 · [本地 Qwen3-TTS](../../assets/voices/claude/README.md)**<br>母音来源为理智书卷克劳德（`flower Sun`，[`09cc8c7b...`](https://fish.audio/zh-CN/m/09cc8c7be7414dddb2c501f566ae62e7/)）<br>备选：[`克劳德`](https://fish.audio/zh-CN/m/6057d32dade54aae8e1065ff76270725/) | `[hesitant, overly polite and nervous]` / `[sighing]` |
| **豆包娘**（邻家萌妹） | `assets/characters/doubao/base/` + `turnarounds/` | **官方圆润亲和邻家少女、元气治愈系笑脸** | **已锁定 · [豆包](https://fish.audio/zh-CN/m/33f931ec7a8749c88cda37f1100a4809/)**（`33f931ec7a8749c88cda37f1100a4809`）<br>备选：[`豆包-清澈梓梓-01`](https://fish.audio/zh-CN/m/da679c6d5f6b4c3bb52cfd236bd1943c/) | `[bright, cheerful, excited fast delivery]` |

### Fish Audio 情绪与节奏速查
- **基础情绪**：`[happy]` `[excited]` `[angry]` `[sad]` `[calm]` `[embarrassed]`
- 日常喜剧对白以 **5.6～6.3 字/秒** 为试听参考。按实际念出的汉字数除以整句秒数，计入句内停顿。保留笑点前的停顿和角色反应，短句以听感为准。
- Gemini、DeepSeek、豆包可分别从约 5.6、5.8、5.9 字/秒起试。Claude 沿用已认可的原速母音。ChatGPT 保留从容的解释口吻，允许低于参考区间。每句按原始语速单独调整，避免对已提速素材重复加速。
- Gemini 娘的长句若太赶，可在转折处试加 `[break]`。[EP01 第 5 句对照](../../episodes/ep01/audio/compare-xanbox/05_S01_compare.mp3)保持 1.15 倍语速，加两处短停顿后全句由 4.31 秒变为 4.62 秒。标签不保证停顿时长，需要精确卡点时分段拼接，单独留白。
- **[副语言与停顿](https://docs.fish.audio/developer-guide/core-features/emotions)**：`[break]`（短停顿） `[long-break]`（长停顿） `[laughing]` `[chuckling]` `[sighing]` `[whispering]` `[soft]` `[clear throat]` `[pause]` `[long pause]`
- **局部包裹**：`<whisper>只压低这几个字</whisper>`
- **进阶描述**：直接写英文语气短语（如 `[through gritted teeth, keeping voice down]`），表现力远高于单个情绪词。

## 四、固定音效贴片清单（`assets/sfx/`，禁止每集重念）

- `gulumi.wav`（`咕噜米`）：清脆上扬带弹簧/吞咽感，翻车定格 0.5s 后切镜。
- `zila.wav`（`滋啦滋啦`）：真实电流短路声，仅“逆天蠢话/气到过载”时配 2 帧雪花噪点。
- `recycle-bin.wav`（`拖进回收站`）：干脆电脑删除/错误提示音“咚！”，配抬手一划抠图拖走。
