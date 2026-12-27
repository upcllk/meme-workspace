# EP01《这车不能坐（冬日省电版）》

[剧本](script.md)已定稿，当前用[分镜](storyboard.md)和 v2 配音核对节奏，试拍视频片段。

## 本地预览与试拍记录

[S01 接 10 秒 S02A 连看](clips/S01_S02A_v3_native_cut.mp4) · [10 秒原片](clips/S02A_v3_vidu_q4_720p_10s.mp4) · [两段提示词和节奏试听](rewrite.html#s02aV3)

[S01 接 8 秒 S02A 连看](clips/S01_S02A_v2_native_cut.mp4) · [8 秒同机位原片](clips/S02A_v2_vidu_q4_720p_8s.mp4) · [看接缝和提示词](rewrite.html#s02aV2)

[S02 新首尾帧并排看](rewrite.html#s02Frames) · S01 原片末帧接试风，整幕目标图收在「撞大运」。下方保留旧版试剪。

[旧版转场试剪与实际提示词](rewrite.html#s01v2) · [22 秒原声试剪](clips/S01_S02A_native_cut.mp4) · [S01 新版原片](clips/S01_v2_vidu_q4_720p_14s.mp4) · [S02A 原片](clips/S02A_vidu_q4_ref2v_720p_8s.mp4)。S02A 拍到「加钱」，后半段尚未生成。两条实扣 560 和 320 积分。

[S01 新首帧与试读](rewrite.html#openingFrame)从[乘客站在车门外](keyframes/S01_start_v2.png)开始，先说摔门，再报尾号。新增两句已试配，[六句连听](audio/S01-slam/S01_preview.mp3)共 13.19 秒。下面的整幕视频和三句改词均为历史方案。

[S01 整幕对照](rewrite.html#full)可以在同一时间点切换 [Q4 原片](clips/S01_full_vidu_q4_720p_16s.mp4)与 [Fish 换声版](clips/S01_full_vidu_q4_720p_16s_fish.mp4)。全能参考 720p、9:16、16 秒，一条实扣 640 积分。页面收录本次提示词。[司机干声](audio/compare-rewrite/S01_driver_xanbox.mp3)和[乘客干声](audio/compare-rewrite/S01_passenger_deepseek.mp3)按角色打包，供参考音色。换声时使用分句原录音。

[三句改词试听与 S01 拍摄提案](rewrite.html)可对比第 05、12、25 句，试听 [S01 干声串联](audio/compare-rewrite/S01_B_readthrough.mp3)，查看三段视频提示词。第 25 句由 xan box 试读大肥鱼的台词。保留原角色的正式配音。[试音参数与时间表](audio/compare-rewrite/manifest.json)的镜内起止为干声估计值。[S01A 原声试片](clips/S01A_vidu_q4_720p_5s.mp4)使用 VIDU Q4 Preview 全能参考，720p、9:16、5 秒，未传干声，实扣 200 积分。后续改为整幕连拍。

[七镜 34 句复审对照](review.html)逐句试听 B 版原声、查看八张关键帧及 S06 试剪。三句改词已经试配，未覆盖定稿。分镜、剧本和剪辑的检查分工见[项目导演技能](../../../.agents/skills/DIRECTING.md)。

[11 句语气标签试听](tags.html)按全剧编号对比 B 版原句和新录音，可[先原后新连听](audio/compare-tags/EP01_tags_11_compare.mp3)，也可[只听新配](audio/compare-tags/EP01_tags_11_new.mp3)。[录音清单](audio/compare-tags/manifest.json)保留两版文本和时长。第 5 句本轮重新合成，早期试音与 B 版全集均保留。要单独带走试听页，在本目录运行 `python pack_voices.py --tags EP01-11句新旧配音对照.html`，需要本机原版乘客干声。

**单文件试听**　单独复制 `voices.html` 会缺少相邻的录音。需要脱离项目目录播放时，在本目录运行 `python pack_voices.py EP01-配音对比-离线版.html`。脚本从本地读取两版配音和旧试音，共 66 份 MP3，嵌入一个新的 HTML 文件。双击新版即可离线试听，原文件保持不变。打包时需要完整的本地音频和 v2 清单。若输出已存在，请指定新文件名。

[音源与试音](voices.html)可以逐句对比司机的 19 句配音。A 是哈Gemi 原版，默认使用 B 版 xan box。可直接听[逐句对比](audio/compare-xanbox/EP01_AB_haGemi_then_xanbox.mp3)或[新版全集](audio/compare-xanbox/EP01_full_xanbox.mp3)。B 版沿用 v2 文本与气口，按 1.15 倍语速合成，乘客沿用原声。[新版时间清单](audio/compare-xanbox/manifest.json)独立保存，原版时间轴不变。[第 5 句停顿对照](audio/compare-xanbox/05_S01_compare.mp3)先播 B 版原句，再播加两处 `[break]` 的试音，未替换全集。[画布全文](EP01_canvas.txt)保留 A 版时码和七镜对白，未定的动作放在末尾导演备注里。

先打开[图文剧本](script.html)，可从头阅读七镜、放大关键帧、试听单句或播放全集。单句试听使用 `audio/compare-xanbox/lines/` 中的 19 条司机配音和 `audio/lines/` 中的 15 条乘客配音。定妆图、尾帧对照和视频试片在页面下方。音频和部分试片仅保存在本机。

双击 [timeline.html](timeline.html) 默认播放 B 版 108.92 秒配音，可切换 A 版 110.96 秒配音，点击分镜或台词可跳转。页面使用本集 `keyframes/` 和对应版本的全集 MP3。原版全集、原版单句和早期试音未纳入版本控制，单独克隆仓库需另备。页面内嵌两版节拍与台词快照，点“读取清单”可临时加载对应版本的清单。

[S07 远景试片](clips/S07_far_hailuo_h3_768p_5s.mp4) 单独查看。试片约 5.18 秒，整镜配音约 12.81 秒。预览页在狂奔动作开始时从首帧切到远景尾帧，动作和音效仅作文字提示。

## 样片与连看云盘归档（大视频不入 Git）

> 本目录 `clips/` 下 27 支 MP4 及匹配 `.gitignore` 的 35 个音频/清单文件已移出 Git 跟踪（本地原件保留并由 `.gitignore` 忽略）。当前 5 支最新样片/连看已备份至 Google Drive `meme-workspace/Gemini-chan Universe/episodes/ep01/`（ID：`1jT7Zv8a3JetOKU7VzgZzE-WbxvD_gptO`，默认仅本人可见；`gdrive readonly info` 未返回 `md5Checksum`，以下记录本地 MD5 供下载校验）：

| 文件名 | 文件 ID | 字节数（已核对远端一致） | 本地 MD5 | 链接 |
| :--- | :--- | ---: | :--- | :--- |
| `S01_S02A_v3_native_cut.mp4` | `11t7gyxOF3Znf6lVVnRCWYjy7WzwalBCT` | `12281615` | `670d1087a5f2bb476a0a7b5a2bb3e35d` | [打开](https://drive.google.com/file/d/11t7gyxOF3Znf6lVVnRCWYjy7WzwalBCT/view?usp=drivesdk) |
| `S01_v2_vidu_q4_720p_14s.mp4` | `1yv9YKP0gMSZ3UlXVwCPFcdoQuxr2WZ1z` | `9202003` | `7aa248548ea65ab99e9c1f3928833987` | [打开](https://drive.google.com/file/d/1yv9YKP0gMSZ3UlXVwCPFcdoQuxr2WZ1z/view?usp=drivesdk) |
| `S02A_v3_vidu_q4_720p_10s.mp4` | `1Ra7nCE4sS0R7JZOZSTcfew1_WSFJeiyE` | `4897379` | `3c3b6b42a311399ab5bae1ad6be22f90` | [打开](https://drive.google.com/file/d/1Ra7nCE4sS0R7JZOZSTcfew1_WSFJeiyE/view?usp=drivesdk) |
| `S06_27_28_29_door_review.mp4` | `1fgivTabMYl1CuqKKzQBBGmsHk8wzLh2k` | `6148922` | `a953a96cf8bbeb8766e133657a204091` | [打开](https://drive.google.com/file/d/1fgivTabMYl1CuqKKzQBBGmsHk8wzLh2k/view?usp=drivesdk) |
| `S07_far_hailuo_h3_768p_5s.mp4` | `1bWgfdyOI-cW3yT8PmSmBZd6zepoTbKyn` | `2502228` | `dee2506f7470f11e6cb396b7ae379040` | [打开](https://drive.google.com/file/d/1bWgfdyOI-cW3yT8PmSmBZd6zepoTbKyn/view?usp=drivesdk) |
