# 奶蛙纪录片史诗工程规格书 v5（`naiwa-epic` · 导演剪辑版）

- **工程目标**：严格复刻暗夜暮光电影质感与完整 `bgm-full.m4a`（`166.85s`，`~115.4 BPM`）配乐节拍，构建 12 个独立 HTML 子场景、18 幕踩点鼓点分镜与动态演进的左上角 HUD 主标题，融合星野/B站考据关键帧、专精系列 UP 真实头像与封面、全量 `125` 张纯正奶蛙梗图库（`naiwa.meme` / `naiwahub.com`，全量 `object-fit: contain` 零裁切呈现）、《奶蛙学》实体封面、清晰高校“流动奶蛙”立牌及加大音量且不切碎的 `Naiwa.mp4` 狂笑原声。
- **画幅与音轨**：`1920x1080` · `30fps` · `166.85s`（配乐 `assets/audio/bgm-full.m4a` `data-volume="0.68"` + Track 5 完整分段 `assets/audio/v3/laugh-*.m4a` `data-volume="0.46–0.90"`）。
- **核心信源与视觉核正**：
  - 个人诞生溯源：普通个人玩家 `纲手[百豪]` 于星野 App（`ID: zNCvQDKfXy` · `2024-10-02 23:23`）随手生成，严格区分于《第七印象》商业 IP 《奶龙》，非任何商业团队打造。
  - 真实 UP 主与高校实拍：全部考据/二创卡片均配置真实 B 站头像（`assets/images/avatars/`）与封面（`assets/images/covers/`），已核验均具备深厚奶蛙/奶家族系列关联，且按要求排除指定无关创作者；《奶蛙学》教材实拍封面（`assets/images/naiwa_textbook_cover.png`）；高校 `S16A` 替换为清晰的宿舍阳台保安与流动奶蛙立牌实拍（`assets/images/campus_dorm_guard.jpg`）、湖南科技大学迎新立牌（`assets/images/campus_hnust_standee.png`）与新生军训立牌（`assets/images/campus_military_standee.jpg`），移除隔窗模糊旧图。
  - 纯正表情包与零遮挡排版：全片仅在 `S05` 保留**唯一一只**放大版透明大笑奶蛙（`sprite-laugh-belly-hd.png` `470x470`），移除后续重复大笑动图、`s031`/`s035`/`s059`/`h27_dot` 及所有表情包下方文字/出处标注；`S06` 为 `5×2` 10 格无裁切表情包、`S07` 升级为 `6×4` 24 格风格统一的生活减压图阵、`S16B` 实现无文字分格标注的加速扩张至 `10×10 = 100` 格密密麻麻纯正奶蛙图阵。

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
5. `S05–S06` (`33.0 – 48.0s`) `compositions/scene-belly-laugh.html`：全片唯一放大版高清捧腹大笑 `sprite-laugh-belly-hd.png` 配 `33.5s` 起完整 `12.55s` 原声笑段 → `41.5s` 起 `5×2` 10 格无文字、零裁切正统奶蛙表情包宇宙（`naiwa.meme` / `naiwahub.com`）。
6. `S07` (`48.0 – 53.0s`) `compositions/scene-decompression.html`：#考公考研破防专用 `6×4` 共 24 格风格统一的纯正奶蛙生活减压梗图（无裁切、零底层描述标签）。
7. `S08–S11` (`53.0 – 83.0s`) `compositions/scene-lost-media.html`：`看仙碎`真实头像与封面立案（`BV1er3x68EZT`） → `看仙碎 × 溯源网友` `2026.08.05`（`BV1ndMk65EwM`）三屏锁定 `zNCvQDKfXy` → 《连你也对我感到畏惧吗，母亲？》配 `3×2` 6 格弃子文学纯正奶蛙反应阵 → `乌一666` × `看仙碎` 溯源双卡 + `纲手[百豪]`私密避险公告。
8. `S12–S13` (`83.0 – 98.53s`) `compositions/scene-root-reunion.html`：3 幕视觉演进桥段（雨夜孤影 → 星野 48 万星光档案拼图 → 暖灯怀抱与创始人头像线索） → `90.2–92.30s` 踩 4 拍鼓点缩放冲刺 → **`92.30s` 主高潮爆点**精准全屏点亮《创造奶蛙》。
9. `S14` (`98.53 – 117.50s`) `compositions/scene-nai-family.html`：六大“奶家人”立绘 1 拍一弹 + 许愿池归档 → **`106.91s` 副歌鼓点爆发**：6 位 B 站专精系列 UP 主（`奶史_`、`暖气杀手aaaa`、`铃溪AIGC`、`格里奶斯`、`泽央zeyang`、`肥鸡煲`）真实头像 + 百万播放封面按鼓点连弹出场并翻转第二弹代表作封面（已移除右上角重复跳舞动图）。
10. `S15` (`117.50 – 131.60s`) `compositions/scene-paintings-study.html`：7 幅世界名画重绘踩点轮展（致敬 `泽央zeyang`） → `125.41s` 展示《奶蛙学》132 页真实实体黄色教材封面（`assets/images/naiwa_textbook_cover.png`）。
11. `S16` (`131.60 – 144.45s`) `compositions/scene-global-culture.html`：`100+` 高校立牌与三张清晰“流动奶蛙”校园实拍（宿舍阳台保安、湖南科技大学迎新立牌、新生军训立牌） → `137.30s` 起 `MILK FROG`（`naiwa.meme` / `naiwahub.com`）100 张纯正奶蛙加速渐缩扩张图阵（隐藏分格数字标签，高密度铺满整屏）。
12. `S17–S18` (`144.45 – 166.85s`) `compositions/scene-legacy-outro.html`：无主之梗双层契约 → `153.50s` 动态黄金舷窗告别（中心 12 帧敬礼热舞奶蛙动画 `sprite-dance.png` + 流动云光与环绕星群贴纸记忆） → `159.05s` 终幕题词淡出黑幕。
