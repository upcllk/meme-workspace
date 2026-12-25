# 《明明不顺路》第一幕

[带字幕](RainPool-01.mp4) · [无字幕](RainPool-01-clean.mp4) · [左侧 Blender 预演与右侧动画](RainPool-01-compare.mp4)

大肥鱼直接使用[雨夜壁纸](input/RP-Rain.png)。哈基米从原设改穿反光马甲，用 ImageGen 绘制[驾驶镜头首帧](input/RP-Driver.png)。两段视频均在本机通过 ComfyUI 的 Tela H3 生成。[完整提示词](prompts.md)包含人物设计和视频节点原文。

| 画面 | 时间线帧号，从 0 起 | 二采原片 | 取用帧号 | 工作流 |
| --- | --- | --- | --- | --- |
| 后排 | 0–205 | [Rain](shots/Rain.mp4) | 0–205 | [画布](Rain.json) · [API](Rain.api.json) |
| 后视镜 | 206–217 | [Driver](shots/Driver.mp4) | 0–11 | [画布](Driver.json) · [API](Driver.api.json) |
| 正面回答 | 218–248 | 同上 | 12–42 | 同上 |

两镜都用同一张输入图连接本镜的角色参考和首帧，分别接入本角色的对白。Ref2VA INT8 一采 864 × 480，3D 潜空间放大后用 FL2VA INT8 二采 1248 × 704。两阶段各 8 步，二采重绘强度 0.25。导入画布时将 [input](input/) 内的两张 PNG 和两段 WAV 放在实例的输入目录中。

[剪辑脚本](assemble.py)调用 FFmpeg，通过前六帧把原壁纸过渡到大肥鱼的动态画面，并缓慢推进。后视镜裁自司机原片，水平翻转后合成。配音、雨声和钢琴取[预演混音](../previs/Mix.wav)的前 10.375 秒。[字幕](act1.ass)在镜面切入前收起上一句。运行脚本会重建三份导出视频。

[验收记录](qc/QC_LOG.md) · [作业编号](job_ids.txt) · [生成记录](LOG.md)
