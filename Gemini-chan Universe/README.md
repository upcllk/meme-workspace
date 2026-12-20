# Gemini-chan Universe

Gemini 娘原创 AI 短视频创作子项目。

> **当前阶段**　EP01《这车不能坐（冬日省电版）》[剧本](episodes/ep01/script.md)已定稿，正在用[分镜](episodes/ep01/storyboard.md)和 v2 配音核对节奏，试拍视频片段。

### EP01 本地预览

[音源与试音](episodes/ep01/voices.html)可对比 S06 的原有试音及正式干声。[画布全文](episodes/ep01/EP01_canvas.txt)保留七镜对白，未定的动作放在末尾导演备注里。

先打开[图文剧本](episodes/ep01/script.html)，可从头阅读七镜、放大关键帧、试听单句或播放全集。单句试听使用本集 `audio/lines/` 下的 34 条 MP3。定妆图、尾帧对照和视频试片在页面下方。音频和部分试片仅保存在本机。

双击 [timeline.html](episodes/ep01/timeline.html) 播放 110.96 秒配音，点击分镜或台词可跳转。页面使用本集 `keyframes/` 和本地的 `audio/EP01_preview_full_v2.mp3`。音频未纳入版本控制，单独克隆仓库需另备。页面内嵌了 `audio/EP01_dialogue_manifest_v2.json` 的节拍与台词快照，点“读取清单”可在本次打开期间加载更新的同版清单。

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
