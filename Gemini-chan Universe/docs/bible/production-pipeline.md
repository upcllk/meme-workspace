# Gemini-chan Universe 标准化短视频制作流程（SOP v1.0）

> **核心原则**：先把 **0 积分文字资产** 做透，再动积分生成图片/视频；**不在 agy 内批量调 `image-generator` 烧额度**——默认由 Agent 输出「**单个可一键复制的提示词代码块（内部直接写明每张参考图路径 + 目标保存路径）**」，用户复制到 Codex App / Updream 网页 / 即梦 / 可灵生成。*(注：聊天回复里直接写本机完整路径，仓库文档仍一律使用相对路径。)*

## 标准 6 步闭环

### 第 1 步：构思与定稿剧本（`episodes/epXX/script.md`）
- 查真实社会/打工痛点（如冬日网约车 PTSD）。
- 严格遵守 `docs/bible/usage-dictionary.md`、`characters.md`、`rules.md` 与 `gemini-universe-writer` Skill。
- 输出完整台词（短句为主，平均 `~9 字/句`）、Fish Audio `[...]` 情绪标签、时长切片与 `gulumi.wav` 等音效触发点。

### 第 2 步：当集换装与场景定妆（`episodes/epXX/storyboard.md` → 资产段）
- **人物不重设计**：只引用 `assets/characters/<role>/turnarounds/turnaround-01.jpg`（及 `base/` 原设图），**换衣不换头**。
- 每集只准备：
  - **出场角色换装定妆图**（1 张/人，如厚棉服+反光马甲、冬装+铁饭盆）。
  - **1 张基准场景图**（锁死当集空间色调、天气与左右座关系）。
- 存盘路径：`assets/characters/<role>/outfits/<ep>-<job>.png`、`episodes/epXX/assets/scene-base.png`。

### 第 3 步：拆解分镜与关键帧（`episodes/epXX/storyboard.md` → 镜表）
- 每一镜写清：**镜号 / 时长 / 景别 / 机位运镜 / 首帧画面提示词 / 尾帧提示词（仅大变形镜头必填，如掉门、跑路）/ 参考图路径**。
- **单镜提示词做减法**：外貌交由参考图锚定，Prompt 专注写**动作、表情、道具、环境光影与机位**。
- **什么时候用 Updream「3D 预演台（白模）」？**
  - 车厢/柜台内固定机位对切：**不需要**。
  - 多人复杂跑动、甩门逃跑等大调度镜头：仅在首尾帧视频抽风时再用网页端 3D 预演台辅助锁机位。

### 第 4 步：图生视频 / 动画生成
- 把定妆图 + 关键帧作为首帧（`image`）/ 尾帧（`last_image`）/ 多参考图（`ref_images`）喂给视频模型（如 Updream `sed2-fast-director` / `kling-v3.0-turbo` 或即梦 / 可灵）。
- 短剧多用 **半身/大头反应特写** 扛台词，远景只留 `1–2s` 交代环境。

### 第 5 步：配音与音效（Fish Audio + 固定 SFX）
- 按 `script.md` 中的 `[...]` 语气标签在 Fish Audio 导出各句音频（语速约 `1.15x` 冷静棒读/老哥直球切换）。
- 复用 `assets/sfx/` 中的固定贴片：`gulumi.wav`（翻车定格 `0.5s`）、`zila.wav`（2 帧雪花电流）、`recycle-bin.wav`（删除“咚”）。

### 第 6 步：剪辑成片与交付检查
- 竖屏为主，底部居中**极简白字黑边**字幕；`尼美舒利` 等纯谐音词**禁贴多余说明花字**。
- **结尾断在最荒诞一秒**：无圆场、无升华、无罐头笑声，直接切黑。
