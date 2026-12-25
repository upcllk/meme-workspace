# 《明明不顺路》第三幕 · 人呢

[第三幕](RainPool-03.mp4) · [前三幕连看](RainPool-01-03.mp4) · [无字幕版](RainPool-03-clean.mp4) · [左 Blender 右动画](RainPool-03-compare.mp4) · [有声预演](Act3-Blender.mp4)

从[第二幕动作版](../act2-motion/Motion.mp4)的托腮姿势接到「哎，不对」，止于「我再打个车回来啊？」。按[原对白](../previs/timing.json)取全片第 548 到 923 帧，24 fps。下车段从第 924 帧的刹车镜头开始。连看版使用[第一幕](../act1/RainPool-01.mp4)和第二幕动作版，重新对齐同一份[混音](../previs/Mix.wav)，不拼接分幕 AAC。

## 剪辑

帧号从 0 开始，下表包含首尾。大肥鱼寻找乘客时，哈基米的上一句尾音从画外传来。等她说完「我啊」，钢琴停，大肥鱼愣一下才反问。

| 全片帧号 | 画面与取用原片 | 动作参考 | 画布与 API |
| --- | --- | --- | --- |
| 548–604 | [起疑，Ask 4–60](shots/Ask.mp4) | [托腮转头](input/Ask.mp4) | [画布](Ask.json) · [API](Ask.api.json) |
| 605–666 | [上了啊，Driver 1–62](shots/Driver.mp4) | [司机两次回答](input/Driver.mp4) | [画布](Driver.json) · [API](Driver.api.json) |
| 667–722 | [空位与探头，Seat 0–55](shots/Seat.mp4) | [越过头枕](input/Seat.mp4) | [画布](Seat.json) · [API](Seat.api.json) |
| 723–747 | 我啊，Driver 81–105 | 同一条司机参考 | 同上方 Driver |
| 748–833 | [愣住、质问，RetortV2 2–87](shots/RetortV2.mp4) | [后仰、前倾](input/Retort.mp4) | [画布](RetortV2.json) · [API](RetortV2.api.json) |
| 834–923 | [下班回家，Home 0–89](shots/Home.mp4) | [反问](input/Home.mp4) | [画布](Home.json) · [API](Home.api.json) |

「我啊」之后的前 11 帧采用后视镜特写。将 RetortV2 第 2–12 帧的眼睛区域水平翻转，叠在同帧雨景和镜框上，第 13 帧切回正常机位。预演仍显示原始动作，方便对照。

## 制作与回放

1. 用 Blender 5.3.1 打开[第三幕工程](Act3.blend)。工程时间轴从 1 开始，保留打包原声。若要从[原预演工程](../previs/RainPool.blend)重建，在本集目录运行 `blender --factory-startup -b -Y previs/RainPool.blend --python-exit-code 1 -P act3/motion.py -- Ask Driver Seat Retort Home`。该操作会重建第三幕工程和五条无声参考。详见[动作脚本](motion.py)。
2. [镜头配置](plan.json)包含提示词、种子、对白编号和源帧范围，每段范围不含结束帧。Driver 连接全片 604–675 与 714–748 帧，跳过的时间用空副驾反打覆盖。模型的两段台词分别对齐各自出镜时间。乘客音轨不混入画外司机的声音。
3. [Ask](input/Ask.png)取上一幕 Lower 最后一帧。[Driver](input/Driver.png)和[Home](input/Home.png)取第二幕原片第 151、96 帧。[空座首帧](input/Seat.png)用 ImageGen 参考 Blender 第 669 帧构图和[雨夜乘客](../act2/input/Passenger.png)绘制，保留[提示词](seat-prompt.txt)。[Retort](input/Retort.png)使用本幕 Ask 二采第 59 帧。
4. 将 [input](input/) 中同名 PNG、MP4、WAV 一起放入 ComfyUI 输入目录，导入对应画布。节点 60 的 LoadVideo 接入节点 4 的 reference_video，首图用于角色参考和首帧。仅 RetortV2 在节点 59 额外加载 Angry.png 并锁尾帧。动作参考 640 × 360，24 fps。Ref2VA INT8 一采 864 × 480，潜空间放大后以 FL2VA INT8 二采 1248 × 704。各 8 步，二采重绘强度 0.25。若从头生成，先用[准备脚本](prepare.py)构建 Ask、Driver、Seat 和 Home，保存 Ask 二采后再准备 RetortV2。
5. [剪辑脚本](assemble.py)用带 libass 的 FFmpeg 和[分幕字幕](act3.ass)导出。运行[核验脚本](verify.py)检查画布、帧数、音频、文件与解码。原片和成片分目录保留。

## 质问镜头复测

[初版](shots/Retort.mp4)在一采就混入动作参考中的简模，二采仍然保留。仅作排查记录，剪辑不使用。可对照[原画布](Retort.json)和[原 API](Retort.api.json)。用 ImageGen 根据大肥鱼的质问首帧和[表情提示词](angry-prompt.txt)绘制[收势图](input/Angry.png)。RetortV2 复用 Retort 的首图、视频、对白及种子，除输出路径外仅增加尾帧约束。

[作业编号](job_ids.txt) · [事件日志](LOG.md) · [核验记录](qc/QC_LOG.md)
