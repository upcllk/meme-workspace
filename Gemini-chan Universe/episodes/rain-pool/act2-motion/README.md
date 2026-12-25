# 《明明不顺路》第二幕动作试剪

[新版第二幕](Motion.mp4) · [无字幕](Motion-clean.mp4) · [左旧右新，原速后半速](Compare.mp4) · [左 Blender 右 Tela，两条未剪动作](Guide.mp4)

这版只重做大肥鱼举手机、放下手机再托腮的过程。[原版](../act2/RainPool-02.mp4)、司机、地图特写、问答和[预演混音](../previs/Mix.wav)保留。对比片只取两段动作，后半段静音慢放。参考对照用两份完整的 56 帧原片，方便看手部轨迹与完成时间。

| 动作 | Blender 帧号 | 动作参考 | 成片取用范围，从零计，含首尾 | 工作流 |
| --- | --- | --- | --- | --- |
| 举起 | 250–305 | [Raise](input/Raise.mp4) | [二采原片](shots/Raise.mp4) 0–37，接回地图 | [画布](Raise.json) · [API](Raise.api.json) |
| 放下 | 493–548 | [Lower](input/Lower.mp4) | [二采原片](shots/Lower.mp4) 8–55，前 8 帧在司机反打期间 | [画布](Lower.json) · [API](Lower.api.json) |

## 动作和生成

[Blender 工程](Motion.blend)保留两段动作及原时间轴的声音。仅上表两段用于渲染，中间为占位。手腕从托腮位置下探，在接触手机到放回腿上期间随手机局部握点运动。头部和肘部各自打关键帧。固定摄影机，24 fps，640 × 360。角色为预演简模。[动作脚本](motion.py)在加载[原预演](../previs/RainPool.blend)的 Blender 5.3.1 内执行，另存本版工程。渲染指定两段后分别以 24 fps 编码成无声视频。

本地 Tela H3 的 LoadVideo 节点 60 接入节点 4 的 reference_video。提示词以 `<Video 1>` 引用动作，参考画面和锁定首尾帧沿用[上一版素材](../act2/input/)。[举手机录音](input/Raise.wav)来自原对白，[收手机音轨](input/Lower.wav)保留听者的静音。Ref2VA INT8 一采 864 × 480，潜空间放大，FL2VA INT8 二采 1248 × 704，各 8 步，二采重绘强度 0.25。动作视频提供引导，模型自行绘制每帧。

## 复现

- [准备脚本](prepare.py)从原工作流和音频生成两套画布、API 和 WAV，并将四张原 PNG 复制到本版 input 供导入。也可直接把原版的 Passenger.png、Phone.png、Reply.png、Rest.png 和本版 [input](input/) 的 MP4、WAV 一起放入 ComfyUI 输入目录。
- [剪辑脚本](assemble.py)用带 libass、drawtext 的 FFmpeg，沿用[原字幕](../act2/act2.ass)和 Windows 微软雅黑字体。[核验脚本](verify.py)使用 PyAV 与 FFmpeg 检查工作流、片长及完整解码。
- [本地任务](job_ids.txt) · [过程记录](LOG.md) · [画面核验](qc/QC_LOG.md)
