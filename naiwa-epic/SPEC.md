# 奶蛙纪录片史诗工程规格书 v6（`naiwa-epic` · 导演剪辑版）

- **工程目标**：严格复刻暗夜暮光电影质感与完整 `bgm-full.m4a`（`166.85s`，`~115.4 BPM`）配乐节拍，构建 12 个独立 HTML 子场景、18 幕踩点鼓点分镜与动态演进的左上角 HUD 主标题，融合星野/B站考据关键帧、专精系列 UP 真实头像与多轮代表作封面、纯正奶蛙梗图库（`naiwa.meme` / `naiwahub.com`，全量 `object-fit: contain` 零裁切呈现）、《奶蛙学》实体封面、清晰高校“流动奶蛙”立牌及加大音量且不切碎的 `Naiwa.mp4` 狂笑原声。
- **画幅与音轨**：`1920x1080` · `30fps` · `166.85s`（配乐 `assets/audio/bgm-full.m4a` `data-volume="0.68"` + Track 5 完整分段 `assets/audio/v3/laugh-*.m4a` `data-volume="0.46–0.90"`）。
- **核心信源与视觉核正**：
  - 个人诞生与重逢时间线：普通个人玩家 `纲手[百豪]` 于星野 App（`ID: zNCvQDKfXy` · `2024-10-02 23:23`）随手生成初代原图；经历群聊潜伏与鬼畜爆火后，于两年后的 **`2026.08`** 全网寻根重逢（清晰区分 `2024` 初创与 `2026` 重逢节点），严格区分于《第七印象》商业 IP 《奶龙》。
  - 真实 UP 主与高校实拍：全部考据/二创卡片均配置真实 B 站头像（`assets/images/avatars/`）与封面（`assets/images/covers/`），为 `S14B` 6 位专精系列 UP（`奶史_`、`暖气杀手aaaa`、`铃溪AIGC`、`格里奶斯`、`泽央zeyang`、`肥鸡煲`）各自核验并配齐 **4 张独立真作品封面**；《奶蛙学》教材实拍封面（`assets/images/naiwa_textbook_cover.png`）；高校 `S16A` 保持三张清晰“流动奶蛙”校园实拍。
  - 纯正表情包与排版一致性：`S06`（`41.5–48.0s`）与 `S07`（`48.0–53.0s`）统一为 **`6×4 = 24` 格**风格协调的密排无裁切纯正奶蛙表情包矩阵；`S10` 优化为 **`5×2 = 10` 格近正方形卡片**（消除此前 `3×2` 扁长方格导致的左右黑边）；`S12` 清理多余片段编号与时间戳；`S16B` 实现加速渐缩扩张至 `10×10 = 100` 格密密麻麻纯正奶蛙图阵。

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
5. `S05–S06` (`33.0 – 48.0s`) `compositions/scene-belly-laugh.html`：全片唯一放大版高清捧腹大笑 `sprite-laugh-belly-hd.png` 配 `33.5s` 起完整 `12.55s` 原声笑段 → `41.5s` 起 `6×4` 共 `24` 格无文字、零裁切正统奶蛙表情包矩阵（与 `S07` 保持一致视觉节律）。
6. `S07` (`48.0 – 53.0s`) `compositions/scene-decompression.html`：#考公考研破防专用 `6×4` 共 24 格风格统一的纯正奶蛙生活减压梗图（无裁切、零底层描述标签）。
7. `S08–S11` (`53.0 – 83.0s`) `compositions/scene-lost-media.html`：`看仙碎`真实头像与封面立案（`BV1er3x68EZT`） → `看仙碎 × 溯源网友` `2026.08.05`（`BV1ndMk65EwM`）三屏锁定 `zNCvQDKfXy` → 《连你也对我感到畏惧吗，母亲？》配 `5×2` 共 `10` 格近正方形弃子文学纯正奶蛙反应阵 → `乌一666` × `看仙碎` 溯源双卡 + `纲手[百豪]`私密避险公告。
8. `S12–S13` (`83.0 – 98.53s`) `compositions/scene-root-reunion.html`：3 幕视觉演进桥段（无碎片编号与内部时间戳标注） → `90.2–92.30s` 以 `2024 → 2026` 点明两年初创至重逢跨度（HUD 同步标注 `2026.08`） → **`92.30s` 主高潮爆点**精准全屏点亮《创造奶蛙》。
9. `S14` (`98.53 – 117.50s`) `compositions/scene-nai-family.html`：六大“奶家人”立绘 1 拍一弹 + 许愿池归档 → **`106.91s` 副歌鼓点爆发**：6 位 B 站专精系列 UP 主（`奶史_`、`暖气杀手aaaa`、`铃溪AIGC`、`格里奶斯`、`泽央zeyang`、`肥鸡煲`）加快节奏于 `~0.36s` 步长快速连弹出场，随后按鼓点连续翻换 **3 轮（共 4 轮/位）**各自真实代表作封面。
10. `S15` (`117.50 – 131.60s`) `compositions/scene-paintings-study.html`：7 幅世界名画重绘踩点轮展（致敬 `泽央zeyang`） → `125.41s` 展示《奶蛙学》132 页真实实体黄色教材封面（`assets/images/naiwa_textbook_cover.png`）。
11. `S16` (`131.60 – 144.45s`) `compositions/scene-global-culture.html`：`100+` 高校立牌与三张清晰“流动奶蛙”校园实拍（宿舍阳台保安、湖南科技大学迎新立牌、新生军训立牌） → `137.30s` 起 `MILK FROG`（`naiwa.meme` / `naiwahub.com`）100 张纯正奶蛙加速渐缩扩张图阵（隐藏分格数字标签，高密度铺满整屏）。
12. `S17–S18` (`144.45 – 166.85s`) `compositions/scene-legacy-outro.html`：无主之梗双层契约 → `153.50s` 动态黄金舷窗告别（中心 12 帧敬礼热舞奶蛙动画 `sprite-dance.png` + 流动云光与环绕星群贴纸记忆） → `159.05s` 终幕题词淡出黑幕。
