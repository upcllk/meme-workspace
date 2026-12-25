# 《明明不顺路》雨夜车流重合成

[9 秒有声片段](Review.mp4) · [左旧右新](Compare.mp4) · [前三幕连看](RainPool-01-03-Glass.mp4) · [收手机](Lower.mp4) · [愣住后质问](Retort.mp4)

保持原配音和动作。两个片段沿用本地 Tela H3 二采原片，重新渲染窗外，未重新采样人物。连看版仍为 924 帧、24 fps、1280 × 720。短片用全片 500–604 和 723–833 帧，把「我啊」也带上。对照版两侧共用原声。

## 镜头和图层

全片按零基计数，下面包含首尾帧。Blender 工程帧号直接对应此表。

| 帧号 | 表演原片 | Blender 侧窗 | Blender 后窗 |
| --- | --- | --- | --- |
| 500–547 | [Lower](../act2-motion/shots/Lower.mp4) 8–55 | [放下手机](Lower-city.mp4) | [后方灯光](Lower-rear.mp4) |
| 548–604 | [Ask](../act3/shots/Ask.mp4) 4–60 | [延续到转头](Ask-city.mp4) | [后方灯光](Ask-rear.mp4) |
| 748–833 | [RetortV2](../act3/shots/RetortV2.mp4) 2–87 | [反应与质问](Retort-city.mp4) | [后方灯光](Retort-rear.mp4) |

第二幕托腮和第三幕开头共用视角，因而继续渲染 57 帧外景直至切回司机。第三幕反应保留原有的 11 帧后视镜，镜外虚焦雨景取自当帧的新侧窗。原始[第二幕](../act2-motion/Motion.mp4)和[第三幕](../act3/RainPool-03.mp4)没有覆盖。

[Blender 工程](Boulevard.blend)内，摄影机沿街移动。车辆各有轨迹，店铺和路灯相对地面不动。Cycles 渲染湿路反射。两台摄影机分别取侧窗和后挡风玻璃的视野。工程保存的是光学处理前的低曝光场景，预览成品以表中的视频为准。合成时给发光区域添加散景和辉光，并将雨滴高光加回玻璃。手机和手指用逐帧轮廓，发丝采用局部背景差分。细发边缘为软遮罩，快速动作处可能有轻微溢色。

## 重建

在本集目录执行。使用 Blender 5.3.1、带 libass 和 drawtext 的 FFmpeg，以及安装了 NumPy、OpenCV 和 PyAV 的项目环境。导出脚本使用微软雅黑粗体。重建会覆盖本目录同名版本，手调工程请先另存。

1. 只重做合成时，直接使用已保存的六段外景，跳到第 3 步。需要修改街景时，调整[场景脚本](street.py)，用以下命令建立工程并依次渲染两个视角。中间序列写入本集的 `work/glass/`。
   ```powershell
   blender -t 9 -b --factory-startup --python-exit-code 1 -P glass/street.py -o '//../work/glass/city-' -f 500..604,748..833 -- --side
   blender -t 9 -b --factory-startup --python-exit-code 1 -P glass/street.py -o '//../work/glass/rear-' -f 500..604,748..833 -- --rear
   ```
2. 运行 `python -B glass/lens.py`，用[镜头处理脚本](lens.py)解码线性亮度并导出外景视频。
3. 运行 `python -B glass/composite.py`，按[遮罩](holdout.py)在[合成脚本](composite.py)中分层。遮罩预览保存在 `work/glass/` 下的 `*-matte.mp4`，白色为外景替换区域。
4. 运行 `python -B glass/assemble.py`。由[剪辑脚本](assemble.py)复用[后视镜](../act3/assemble.py)构图、分幕字幕和[混音](../previs/Mix.wav)。
5. 运行 `python -B glass/verify.py`。用[核验脚本](verify.py)检查完整解码、尺寸、帧数、音画长度、混音相关性、文档链接与灯光运动。

## 复测

对两版连看视频采用同样的低通滤波，降低贴在车窗上的细小水滴对角点跟踪的影响。左侧窗区域水平光流中位数按每帧像素计，正数向右。第 506–524 帧由 −9.20 变为 +1.65。第 545–551 帧跨越两幕，结果为 +1.28。第 759–783 帧由近零变为 +1.52，第 784–833 帧为 +1.21。两个可见侧窗区间每连续六次位移的中位数均为正。光流只衡量画面局部运动。连看音轨与原混音的相关系数为 0.99951。
