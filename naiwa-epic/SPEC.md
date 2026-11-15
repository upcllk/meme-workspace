# 奶蛙纪录片史诗工程规格书 v2（`naiwa-epic` · 导演剪辑版）

- **工程目标**：严格复刻参考视频 BV1DLs56REqV（《人类第一次飞上天》）的暗夜暮光电影质感与完整 `bgm-full.m4a`（`166.85s`）配乐，构建 12 个独立 HTML 子场景、18 幕高密度节奏分镜、随故事章节动态演进的左上角 HUD 主标题，并融合真实星野/B站考据关键帧、7 幅世界名画“蛙化”重绘、透明帧动画精灵图及原版“捂肚狂笑”鬼畜音效。
- **画幅与音轨**：`1920x1080` · `30fps` · `166.85s`（配乐 `assets/audio/bgm-full.m4a` + Track 5 笑声特效 `assets/audio/laugh-user-*.m4a`）。
- **核心信源与视觉核正**：
  - `纲手[百豪]` 为星野 App 原作者 ID（`ID: zNCvQDKfXy` · 创建 `2024-10-02 23:23`），搭配本人星野**春日野穹头像**（`assets/images/gangshou-avatar.png`）。
  - 真实星野页面与 B 站考据截帧位于 `assets/images/keyframes/`（`kf_xingye_id.png`、`kf_xingye_chat.png`、`kf_konglongshi_archive.png`、`kf_naishu_pool.png`）。
  - 7 幅世界名画重绘展图位于 `assets/images/paintings/`，配合 15 张确定性 `steps(N)` 透明精灵表位于 `assets/sprites/`（含基于用户实拍 `Naiwa.mp4` 提取的 12 帧透明大笑 `sprite-laugh-belly-hd.png`）。

## 动态 HUD 主标题章节总表

1. `0.0 – 13.0s`：**算力边缘的意外** (`AN ACCIDENT IN LATENT SPACE`)
2. `13.0 – 33.0s`：**星野里的一条幽灵** (`A GHOST INSIDE XINGYE`)
3. `33.0 – 53.0s`：**赛博第一次笑出声** (`THE FIRST CYBER BELLY LAUGH`)
4. `53.0 – 83.0s`：**失传媒体通缉令** (`THE LOST MEDIA MANHUNT`)
5. `83.0 – 97.5s`：**小奶蛙找到妈妈** (`THE FROG FINDS ITS MOTHER`)
6. `97.5 – 116.5s`：**奶式宇宙大爆炸** (`THE NAI-VERSE EXPANSION`)
7. `116.5 – 143.0s`：**大油画时代与百所高校** (`GREAT ART & 100+ CAMPUSES`)
8. `143.0 – 160.5s`：**无主之梗 · 免费狂欢** (`NO MASTER, ONLY LAUGHTER`)

## 全片 12 场景 / 18 幕分镜时间轴（`0.00s – 166.85s`）

1. `S01` (`0.0 – 4.8s`) `compositions/scene-archival.html`：星野零号帧 `kf_xingye_id.png`、`zNCvQDKfXy`、`“他是奶龙。是你的龟龟。你是胖猫。”` 与偷看精灵 `sprite-look.png`。
2. `S02` (`4.8 – 10.5s`) `compositions/scene-formula.html`：标准模型 `1.000` 红线划除 → `0.0033` 凸肚黑手怪蛙，叠加原始开场白贴条。
3. `S03` (`10.5 – 18.5s`) `compositions/scene-silhouette.html`：`纲手[百豪]`（春日野穹头像）点击公开键，暮光山脊金光剪影首登 + 害羞精灵，落点叠加 `15.8s` 窃笑音效。
4. `S04` (`18.5 – 33.0s`) `compositions/scene-drifting.html`：`恐龙世`（2024.12 截屏停更断点）、144P 群聊漂流与街头传单都市传说（`乌一666` / `看仙碎`考据）、`2025-01-25 龙蛙/奶蛙` 命名点 + 爬行精灵 `sprite-crawl.png`。
5. `S05–S06` (`33.0 – 48.0s`) `compositions/scene-belly-laugh.html`：33s 声波震荡爆笑爆发（空耳弹幕 + 12 帧透明 `sprite-laugh-belly-hd.png`）→ 41.5s 四格动图暴走（像素狂笑/悬空/躺平/街舞）+ 高频鬼畜笑声双连击。
6. `S07` (`48.0 – 53.0s`) `compositions/scene-decompression.html`：情绪卸载矩阵贴纸（#考公考研破防专用 / #体面人退散）四宫格表情与干脆笑声收尾。
7. `S08–S11` (`53.0 – 83.0s`) `compositions/scene-lost-media.html`：看仙碎（`BV1er3x68EZT`）立案 → 優纱yusa × 看仙碎（`BV1ndMk65EwM` 141.5万播）实锤三屏锁定 `zNCvQDKfXy` → 《连你也对我感到畏惧吗，母亲？》名场面与 3950 赞诗歌 → 梗的知识（`BV1T18c64EKd`）× 妙木山牛蛙仙人（`BV1mMgL6EEPK`）“寻找奶蛙之母”集结。
8. `S12–S13` (`83.0 – 97.5s`) `compositions/scene-root-reunion.html`：83–90s 雨夜静谧桥段（`meme-rain-window.jpg`）→ 90–92s 巨型金光年代 `2024 · 10 · 02` → `92.0s` 副歌极光全屏点亮《创造奶蛙》（`meme-creation-of-naiwa.jpg`）与鼓掌狂笑点缀。
9. `S14` (`97.5 – 116.5s`) `compositions/scene-nai-family.html`：六大“奶家人”透明立绘齐聚 + `kf_naishu_pool.png`（《第一次奶界大战》热评）→ B 站三大二创 UP 主接力卡（`奶史_`、`暖气杀手aaaa`、`铃溪AIGC`）。
10. `S15` (`116.5 – 130.0s`) `compositions/scene-paintings-study.html`：7 幅世界名画重绘连展（拿破仑、神奈川冲浪里、呐喊、星月夜、最后的晚餐、睡莲、雅典学院，致敬 `泽央zeyang BV13yJR68EXH`）→ 132 页 LaTeX《奶蛙学》教材（`EspressoOcean BV18wxd6zEfZ`）。
11. `S16` (`130.0 – 143.0s`) `compositions/scene-global-culture.html`：`100+` 高校 1:1 纸板立牌计数器 → `MILK FROG` 全球航线与 `naiwa.meme` / `naiwahub.com` 档案库。
12. `S17–S18` (`143.0 – 166.85s`) `compositions/scene-legacy-outro.html`：无主之梗双层版权默契（不卖货、守红线）→ 致敬原片黄金飞机舷窗远景奶蛙微笑告别 → 终幕题词《致敬每一次不被定义的失控笑声》淡出黑幕。
