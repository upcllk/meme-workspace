# Gemini-chan Universe

Gemini 娘原创 AI 短视频创作子项目。

> **当前阶段**　EP01《这车不能坐（冬日省电版）》[剧本](episodes/ep01/script.md)已定稿，正在用[分镜](episodes/ep01/storyboard.md)和 v2 配音核对节奏，试拍视频片段。

### EP01 本地预览

[S01 接 10 秒 S02A 连看](episodes/ep01/clips/S01_S02A_v3_native_cut.mp4) · [10 秒原片](episodes/ep01/clips/S02A_v3_vidu_q4_720p_10s.mp4) · [两段提示词和节奏试听](episodes/ep01/rewrite.html#s02aV3)

[S01 接 8 秒 S02A 连看](episodes/ep01/clips/S01_S02A_v2_native_cut.mp4) · [8 秒同机位原片](episodes/ep01/clips/S02A_v2_vidu_q4_720p_8s.mp4) · [看接缝和提示词](episodes/ep01/rewrite.html#s02aV2)

[S02 新首尾帧并排看](episodes/ep01/rewrite.html#s02Frames) · S01 原片末帧接试风，整幕目标图收在「撞大运」。下方保留旧版试剪。

[旧版转场试剪与实际提示词](episodes/ep01/rewrite.html#s01v2) · [22 秒原声试剪](episodes/ep01/clips/S01_S02A_native_cut.mp4) · [S01 新版原片](episodes/ep01/clips/S01_v2_vidu_q4_720p_14s.mp4) · [S02A 原片](episodes/ep01/clips/S02A_vidu_q4_ref2v_720p_8s.mp4)。S02A 拍到「加钱」，后半段尚未生成。两条实扣 560 和 320 积分。

[S01 新首帧与试读](episodes/ep01/rewrite.html#openingFrame)从[乘客站在车门外](episodes/ep01/keyframes/S01_start_v2.png)开始，先说摔门，再报尾号。新增两句已试配，[六句连听](episodes/ep01/audio/S01-slam/S01_preview.mp3)共 13.19 秒。下面的整幕视频和三句改词均为历史方案。

[S01 整幕对照](episodes/ep01/rewrite.html#full)可以在同一时间点切换 [Q4 原片](episodes/ep01/clips/S01_full_vidu_q4_720p_16s.mp4)与 [Fish 换声版](episodes/ep01/clips/S01_full_vidu_q4_720p_16s_fish.mp4)。全能参考 720p、9:16、16 秒，一条实扣 640 积分。页面收录本次提示词。[司机干声](episodes/ep01/audio/compare-rewrite/S01_driver_xanbox.mp3)和[乘客干声](episodes/ep01/audio/compare-rewrite/S01_passenger_deepseek.mp3)按角色打包，供参考音色。换声时使用分句原录音。

[三句改词试听与 S01 拍摄提案](episodes/ep01/rewrite.html)可对比第 05、12、25 句，试听 [S01 干声串联](episodes/ep01/audio/compare-rewrite/S01_B_readthrough.mp3)，查看三段视频提示词。第 25 句由 xan box 试读大肥鱼的台词。保留原角色的正式配音。[试音参数与时间表](episodes/ep01/audio/compare-rewrite/manifest.json)的镜内起止为干声估计值。[S01A 原声试片](episodes/ep01/clips/S01A_vidu_q4_720p_5s.mp4)使用 VIDU Q4 Preview 全能参考，720p、9:16、5 秒，未传干声，实扣 200 积分。后续改为整幕连拍。

[七镜 34 句复审对照](episodes/ep01/review.html)逐句试听 B 版原声、查看八张关键帧及 S06 试剪。三句改词已经试配，未覆盖定稿。分镜、剧本和剪辑的检查分工见[项目导演技能](../.agents/skills/DIRECTING.md)。

[11 句语气标签试听](episodes/ep01/tags.html)按全剧编号对比 B 版原句和新录音，可[先原后新连听](episodes/ep01/audio/compare-tags/EP01_tags_11_compare.mp3)，也可[只听新配](episodes/ep01/audio/compare-tags/EP01_tags_11_new.mp3)。[录音清单](episodes/ep01/audio/compare-tags/manifest.json)保留两版文本和时长。第 5 句本轮重新合成，早期试音与 B 版全集均保留。要单独带走试听页，在本集目录运行 `python pack_voices.py --tags EP01-11句新旧配音对照.html`，需要本机原版乘客干声。

**单文件试听**　单独复制 `voices.html` 会缺少相邻的录音。需要脱离项目目录播放时，在 `episodes/ep01/` 运行 `python pack_voices.py EP01-配音对比-离线版.html`。脚本从本地读取两版配音和旧试音，共 66 份 MP3，嵌入一个新的 HTML 文件。双击新版即可离线试听，原文件保持不变。打包时需要完整的本地音频和 v2 清单。若输出已存在，请指定新文件名。

[音源与试音](episodes/ep01/voices.html)可以逐句对比司机的 19 句配音。A 是哈Gemi 原版，默认使用 B 版 xan box。可直接听[逐句对比](episodes/ep01/audio/compare-xanbox/EP01_AB_haGemi_then_xanbox.mp3)或[新版全集](episodes/ep01/audio/compare-xanbox/EP01_full_xanbox.mp3)。B 版沿用 v2 文本与气口，按 1.15 倍语速合成，乘客沿用原声。[新版时间清单](episodes/ep01/audio/compare-xanbox/manifest.json)独立保存，原版时间轴不变。[第 5 句停顿对照](episodes/ep01/audio/compare-xanbox/05_S01_compare.mp3)先播 B 版原句，再播加两处 `[break]` 的试音，未替换全集。[画布全文](episodes/ep01/EP01_canvas.txt)保留 A 版时码和七镜对白，未定的动作放在末尾导演备注里。

先打开[图文剧本](episodes/ep01/script.html)，可从头阅读七镜、放大关键帧、试听单句或播放全集。单句试听使用 `audio/compare-xanbox/lines/` 中的 19 条司机配音和 `audio/lines/` 中的 15 条乘客配音。定妆图、尾帧对照和视频试片在页面下方。音频和部分试片仅保存在本机。

双击 [timeline.html](episodes/ep01/timeline.html) 默认播放 B 版 108.92 秒配音，可切换 A 版 110.96 秒配音，点击分镜或台词可跳转。页面使用本集 `keyframes/` 和对应版本的全集 MP3。原版全集、原版单句和早期试音未纳入版本控制，单独克隆仓库需另备。页面内嵌两版节拍与台词快照，点“读取清单”可临时加载对应版本的清单。

[S07 远景试片](episodes/ep01/clips/S07_far_hailuo_h3_768p_5s.mp4) 单独查看。试片约 5.18 秒，整镜配音约 12.81 秒。预览页在狂奔动作开始时从首帧切到远景尾帧，动作和音效仅作文字提示。

## 目录索引

### 1. 现行正式基线（`docs/bible/`）——写剧本/做分镜只看这里
- [`docs/bible/usage-dictionary.md`](docs/bible/usage-dictionary.md)：**严格口语用法字典 v1.0**（真实谐音、词性槽位、禁区反例与三档裁定）
- [`docs/bible/lexicon.md`](docs/bible/lexicon.md)：全宇宙共享词库总纲、音画触发规范与淘汰词黑名单
- [`docs/bible/characters.md`](docs/bible/characters.md)：五位 AI 娘人设矩阵、现实熟人映射与防撞型边界
- [`docs/bible/rules.md`](docs/bible/rules.md)：纯单元剧结构定位、MJ 可复用 5 条喜剧铁律、配音与剪辑 3 条铁律
- [`docs/bible/visual-voice-cards.md`](docs/bible/visual-voice-cards.md)：五位 AI 娘视觉底图锚点、按集换装规范与配音参数卡（含 MJ 校园实测结论）
- [`docs/bible/production-pipeline.md`](docs/bible/production-pipeline.md)：标准化 6 步短视频制作流程（SOP v1.0）

### 2. 外部参考与调研原文（`docs/references/`）——只读溯源，不直接进正片
- [`docs/references/mj-universe-lexicon.md`](docs/references/mj-universe-lexicon.md)：MJ 宇宙高频词全表、底层公式与 T0/T1/T2 传播分级
- [`docs/references/mj-universe-mechanisms.md`](docs/references/mj-universe-mechanisms.md)：MJ 宇宙喜剧机制 9 大维度与 5 条视频时间轴拆解
- [`docs/references/sources.md`](docs/references/sources.md)：调研范围、已核对合集 ID 与待补核的 5 个 B 站 BV 号

### 3. 历史演进与废案归档（`docs/archive/`）——防回滚
- [`docs/archive/evolution-log.md`](docs/archive/evolution-log.md)：从早期初稿到 v0.5 正式基线的取舍记录

### 4. 单集生产与共享素材
- [`episodes/_template/`](episodes/_template/)：纯单元剧单集模板（`script.md`、`storyboard.md`）
- `assets/characters/`：角色立绘、三视图与参考图
- `assets/props/`：道具贴图与花字素材（如电子香、药盒花字）
- `assets/sfx/`：固定触发音效（`咕噜米` / `滋啦滋啦` / `回收站咚`）

协作与创作硬性规则见 [`AGENTS.md`](AGENTS.md)。
