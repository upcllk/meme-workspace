# 《明明不顺路》第二幕 · 六块

[第二幕](RainPool-02.mp4) · [前两幕连看](RainPool-01-02.mp4) · [无字幕](RainPool-02-clean.mp4) · [左侧 Blender 预演与右侧动画](RainPool-02-compare.mp4)

从[第一幕](../act1/README.md)的「拼车便宜六块啊」接到大肥鱼重新托腮。沿用[预演混音](../previs/Mix.wav)与原配音，按 24 fps 取第 249 至 547 帧。下一句「哎，不对」从第 548 帧开始，留给第三幕。

| 画面 | 全片帧号，含首尾 | 原片帧号，从 0 起 |
| --- | --- | --- |
| 愣神近景 | 249–260 | Passenger 0–5，每帧保持两帧 |
| 举手机 | 261–286 | Passenger 12–37 |
| 地图特写 | 287–320 | Passenger 38–71，裁出两条岔路 |
| 质问 | 321–357 | Passenger 72–108 |
| 快车反问 | 358–434 | Driver 2–78 |
| 贵六块啊 | 435–468 | Reply 0–33 |
| 那你叫唤个啥 | 469–499 | Driver 113–143，切近景 |
| 放下手机 | 500–515 | Reply 62–77 |
| 回到窗边 | 516–547 | Reply 84–115 |

## 素材和复现

| 二采原片 | 首帧来源 | 画布和 API |
| --- | --- | --- |
| [Passenger](shots/Passenger.mp4) | [第一幕后排](../act1/shots/Rain.mp4)第 205 帧，尾帧为[亮手机动作参考](input/Phone.png) | [画布](Passenger.json) · [API](Passenger.api.json) |
| [Driver](shots/Driver.mp4) | [第一幕司机](../act1/shots/Driver.mp4)第 42 帧 | [画布](Driver.json) · [API](Driver.api.json) |
| [Reply](shots/Reply.mp4) | Passenger 第 108 帧，尾帧为[开场壁纸](input/Rest.png) | [画布](Reply.json) · [API](Reply.api.json) |

在本机 ComfyUI 使用 Tela H3。将 [input](input/) 的 PNG 与 WAV 置于实例输入目录后导入画布。每镜以首帧作参考，单独接入当前角色的对白。Ref2VA INT8 一采 864 × 480，经 3D 潜空间放大后用 FL2VA INT8 二采 1248 × 704。各 8 步，二采重绘强度 0.25。详见[完整提示词](prompts.md)和[种子与帧数](plan.json)。

运行 [assemble.py](assemble.py) 用带 libass 的 FFmpeg 和[字幕](act2.ass)重建四个版本。连看版从头截取同一条预演混音。运行 [verify.py](verify.py) 使用 PyAV 和 FFmpeg 检查画布、链接、音画时长和解码。

[检查记录](qc/QC_LOG.md) · [本地任务](job_ids.txt) · [生成记录](LOG.md)
