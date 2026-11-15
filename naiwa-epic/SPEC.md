# 奶蛙纪录片史诗工程规格书 v9（`naiwa-epic` · 导演剪辑版）

- **工程目标**：严格复刻暗夜暮光电影质感与完整 `bgm-full.m4a`（`166.85s`，`~115.4 BPM`）配乐节拍，构建 12 个独立 HTML 子场景、18 幕踩点鼓点分镜与动态演进的左上角 HUD 主标题，融合星野/B站考据关键帧、专精系列 UP 真实头像与多轮同步封面/标题/BV号/播放量、20 幅名画 5 轮 3D 翻牌展、全片零重复的 223 张纯正奶蛙梗图（`S06` + `S07` + `S16B` + `S18A` 互不重合）、《奶蛙学》实体封面、清晰高校“流动奶蛙”立牌及完整 `Naiwa.mp4` 狂笑原声。
- **画幅与音轨**：`1920x1080` · `30fps` · `166.85s`（配乐 `assets/audio/bgm-full.m4a` `data-volume="0.68"` + Track 5 完整分段 `assets/audio/v3/laugh-*.m4a` `data-volume="0.46–0.90"`）。
- **核心信源与 v9 视觉升级（继承 v8）**：
  - **全片表情包去重池**：`S06`（24 张）、`S07`（24 张）、`S16B`（169 张）与 `S18A`（6 张）全量去重，共 223 张引用零跨幕重复。
  - **`S10` 弃子文学特辑**（`compositions/scene-lost-media.html`）：左侧保留“连你也对我感到畏惧吗，母亲？”名台词原画，右侧重构为弃子文学经典引文 + 3 张 B 站二创代表画面（`assets/images/fanart/BV1boaW6PEko.jpg`、`BV14jnb62EMn.jpg`、`BV1N9YA6zEvw.jpg`）+ 3 条 B 站高赞实名热评摘要（`@桃饱想会员`、`@地下海的Zombies`、`@七月的一只三花猫`）。
  - **`S12` 清晰横向寻母残片**（`compositions/scene-root-reunion.html`）：用清晰高辨识度横向局部截取（`assets/images/keyframes/xingye_top_id.png`、`xingye_time_strip.png`）与创始人圆形头像（`assets/images/avatars/gangshou-avatar.png`）构建 `CLUE 01–03` 寻母线索卡，保留左翼暴雨夜推镜画框与斜向雨雾光泽。
  - **`S14B` 7 轮稳健 3D 翻牌同步连弹**（`compositions/scene-nai-family.html`）：`6` 位专精 UP（`奶史_`、`暖气杀手aaaa`、`铃溪AIGC`、`格里奶斯`、`泽央zeyang`、`肥鸡煲`）依次登场后，以 **`1.50s` 轮次间隔**触发 **6 次波浪翻牌（共 7 轮 / 42 部互异代表作）**，组内卡片翻转级联放慢至 **`0.14s`**（约 3 倍慢速）；采用不透明**两段式 3D Y 轴翻牌**（旧封面 `0→90°` 隐藏后新封面 `-90°→0` 显露，零半透重影）并同步更新顶部 `BV` 号及底部《作品名》与播放量。
  - **`S15` 20 幅世界名画 5 轮 3D 翻牌展**（`compositions/scene-paintings-study.html`）：在 `0–7.91s` 局部（接《奶蛙学》前）重构为大油画时代 4 框亮屏联展，开场 4 张全亮展示后，按卡 `1 → 2 → 3 → 4` 顺序进行 **4 次波浪翻牌（共 5 轮 / 20 幅互异油画素材，存于 `assets/images/paintings/`）**；轮次间隔 **`1.60s`**、组内级联 **`0.20s`**，搭配近 `1:1` 博物馆画框（`inset: 185px 88px 315px 88px`）与两段式 3D 翻牌同步更新画作名与流派署名，顶栏展标于中途从《西方美术史全员“蛙化”》平滑切换至《雅俗共赏 · 殿堂艺术走进百万流水席》。
  - **`S16B` 再增三层 `13×13 = 169` 高密矩阵**（`compositions/scene-global-culture.html`）：`MILK FROG` 开源表情墙由 `10×10` 再扩 3 层至 **`13×13`（169 张独立梗图）**，并在 `5.72–11.02s` 局部内加速推满整框。
  - **`S18A` 对称双层告别星座**（`compositions/scene-legacy-outro.html`）：保留金色舞动奶蛙舷窗与上排 6 元素，在两侧下方对称增设两枚宽幅记忆卡片（`assets/images/meme-creation-of-naiwa.jpg`、`campus_hnust_standee.png`）、两枚纯正像素动态精灵（`assets/sprites/sprite-shy.png`、`sprite-crawl.png`）及两枚未使用方形贴纸（`v5a_n011_dot-naiwa-0126.png`、`v5a_n045_dot-naiwa-0569.png`），底沿安全避让 `y>=740px` 字幕区。

## 动态 HUD 主标题章节总表

1. `0.0 – 13.0s`：**算力边缘的意外** (`AN ACCIDENT IN LATENT SPACE`)
2. `13.0 – 33.0s`：**星野里的一条幽灵** (`A GHOST INSIDE XINGYE`)
3. `33.0 – 53.0s`：**赛博第一次笑出声** (`THE FIRST CYBER BELLY LAUGH`)
4. `53.0 – 83.0s`：**失传媒体通缉令** (`THE LOST MEDIA MANHUNT`)
5. `83.0 – 98.53s`：**小奶蛙找到妈妈** (`THE FROG FINDS ITS MOTHER`)
6. `98.53 – 117.50s`：**奶式宇宙大爆炸** (`THE NAI-VERSE EXPANSION`)
7. `117.50 – 144.45s`：**大油画时代与百所高校** (`GREAT ART & 100+ CAMPUSES`)
8. `144.45 – 159.05s`：**无主之梗 · 免费狂欢** (`NO MASTER, ONLY LAUGHTER`)

## 全片 12 场景 / 18 幕鼓点分镜时间轴（`0.00s – 166.85s`）

1. `S01` (`0.0 – 4.8s`) `compositions/scene-archival.html`：星野零号帧 `kf_xingye_id.png`、`zNCvQDKfXy` 与《第七印象》商业版《奶龙》区分。
2. `S02` (`4.8 – 10.5s`) `compositions/scene-formula.html`：`1.000` 商业 IP（第七印象）红线划除 → `0.0033` 个人玩家`纲手[百豪]`随手跑偏畸变。
3. `S03` (`10.5 – 18.5s`) `compositions/scene-silhouette.html`：`纲手[百豪]`点击公开，山脊金光剪影首登 + `15.6s` 窃笑铺垫。
4. `S04` (`18.5 – 33.0s`) `compositions/scene-drifting.html`：`恐龙世`（2024.12 截屏停更断点）、144P 群聊漂流、`2025-01-25 龙蛙/奶蛙` 命名点。
5. `S05–S06` (`33.0 – 48.0s`) `compositions/scene-belly-laugh.html`：高清捧腹大笑 `sprite-laugh-belly-hd.png` 配 `33.5s` 起完整原声笑段 → `41.5s` 起 `6×4` 共 24 格独立表情包矩阵（与 `S07`/`S16B`/`S18A` 零重复）。
6. `S07` (`48.0 – 53.0s`) `compositions/scene-decompression.html`：`6×4` 共 24 格独立奶蛙减压梗图（无裁切、与其余场景零重复）。
7. `S08–S11` (`53.0 – 83.0s`) `compositions/scene-lost-media.html`：`看仙碎`立案 → `2026.08.05` 锁定 `zNCvQDKfXy` → `S10` 弃子文学二创画幅与 3 条 B 站热评 → `乌一666` × `看仙碎` 溯源双卡 + `纲手[百豪]`公告。
8. `S12–S13` (`83.0 – 98.53s`) `compositions/scene-root-reunion.html`：雨夜画框 + `CLUE 01–03` 清晰横向证据条（`2024-10-02 23:23` 诞生时间戳与头像） → `2024 → 2026` 两年重逢节点 → **`92.30s` 主高潮爆点**全屏点亮《创造奶蛙》。
9. `S14` (`98.53 – 117.50s`) `compositions/scene-nai-family.html`：六大“奶家人”立绘 1 拍一弹 + 许愿池归档 → `106.91s` 起 6 位专精 UP **7 轮稳健 3D 翻牌连弹**（`42` 部作品四同步，`1.50s` 轮次间隔 / `0.14s` 卡片级联）。
10. `S15` (`117.50 – 131.60s`) `compositions/scene-paintings-study.html`：**20 幅油画名作 4 框 5 轮顺序 3D 翻牌展**（`1.60s` 轮次间隔 / `0.20s` 卡 `1→2→3→4` 级联） → `125.41s` 展示《奶蛙学》132 页实体黄色教材封面。
11. `S16` (`131.60 – 144.45s`) `compositions/scene-global-culture.html`：`100+` 高校立牌与三张“流动奶蛙”校园实拍 → `137.30s` 起 `MILK FROG`（`naiwa.meme` / `naiwahub.com`） **`13×13` 共 169 张**全独立纯正奶蛙梗图加速扩张至满框。
12. `S17–S18` (`144.45 – 166.85s`) `compositions/scene-legacy-outro.html`：无主之梗双层契约 → `153.50s` 金色舷窗敬礼热舞奶蛙与上下两排对称 12 元素记忆星座告别 → `159.05s` 终幕题词淡出黑幕。
