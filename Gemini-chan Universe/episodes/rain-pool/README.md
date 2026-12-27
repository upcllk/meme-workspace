# 《明明不顺路》有声预演

[播放带字幕的预演](previs/RainPool.mp4) · [Blender 工程](previs/RainPool.blend) · [剧本](script.md)

对白录制后按实际时长排镜，共 1,269 帧，24 fps，52.875 秒。画面为 Blender 简模，口型按声量开合。后视镜用独立机位模拟，车窗的精细倒影、手指接触和下车步态留给正式动画。

## 试听

- [纯对白](audio/Dialogue.mp3)和[逐句录音](audio/lines/)保留全部 21 句。Fish Audio 使用 s3-pro-free，大肥鱼沿用「蓝色大肥鱼」。预演时默认 B 版公开音色不可用，哈基米使用项目 A 版「哈Gemi」。
- [混音试听](audio/Radio.mp3)含钢琴、雨声、车内环境声和动作音效。[混音原轨](previs/Mix.wav)已打包到工程。打开工程后在相机视图播放，中文字幕仅见于导出视频。
- [录音及口型时间](previs/timing.json)用从零起算的帧号，结束帧不含在内。Blender 时间轴从第 1 帧起算。[字幕](previs/dialogue.ass)按两位角色分色。

## 节奏检查

| 片内时间 | 事件 |
| --- | --- |
| 00:10.21 | 「拼车便宜六块啊」收音，第一次停琴 |
| 00:21.77 | 大肥鱼重新托腮，钢琴从头弹 |
| 00:31.04 | 司机回答「我啊」，第二次停琴 |
| 00:40.50 | 「扫码的，这给我带哪来了？」 |
| 00:51.58 | 「我接你大爷」收音，空半秒 |
| 00:52.08 | 「他七点半」，收音后切黑 |

## 调整

[混音脚本](mix.py)用 Python、NumPy 和 PyAV 读取逐句录音，生成对白 WAV、混音、时间表和字幕。[场景脚本](previs/layout.py)在 Blender 5.3.1 中创建角色、动作和机位，并打包声音。重新运行脚本会重建同名文件，手调工程请先另存。若替换录音导致时长变化，还要按新时间表调整动作关键帧及切镜点。

## 里程碑成片云盘归档（大视频不入 Git）

> 本目录共 48 支 MP4 已移出 Git 跟踪（本地原件保留并由 `.gitignore` 忽略）。以下 8 支各幕及重合成里程碑视频已备份至 Google Drive `meme-workspace/Gemini-chan Universe/episodes/rain-pool/`（ID：`1AMuCUNfezDSLtlCZ98MU8S0djzd9rzpD`，默认仅本人可见；`gdrive readonly info` 未返回 `md5Checksum`，以下记录本地 MD5 供下载校验）：

| 文件名 | 说明 | 文件 ID | 字节数（已核对远端一致） | 本地 MD5 | 链接 |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `RainPool-01-03-Glass.mp4` | 最新前三幕连看（雨夜车流重合成） | `1vsw7Mb3w1YO2_QSd3c1v5p6EbOTyIs6X` | `44476681` | `69179585e8ca97d8215fea08470b22ae` | [打开](https://drive.google.com/file/d/1vsw7Mb3w1YO2_QSd3c1v5p6EbOTyIs6X/view?usp=drivesdk) |
| `RainPool-01-03.mp4` | 前三幕连看（初版外景） | `19AmV0lWjAcs3pM70Mw_uk99rvi_09Gdd` | `39057087` | `d3cc7562b0692ef04ab4706a9e4224b7` | [打开](https://drive.google.com/file/d/19AmV0lWjAcs3pM70Mw_uk99rvi_09Gdd/view?usp=drivesdk) |
| `RainPool-03.mp4` | 第三幕（带字幕） | `1WIniUBxz5v8khx75B5UGZxaKFH7mchK9` | `16345932` | `b41aed552086352d0eced5603a76239a` | [打开](https://drive.google.com/file/d/1WIniUBxz5v8khx75B5UGZxaKFH7mchK9/view?usp=drivesdk) |
| `Motion.mp4` | 第二幕动作修订版 | `1CeHVWsh277Ju4yfqGHzKZXw1E8n0ZsVp` | `15106390` | `e1b534b4b2c9bad0416f79d09df4a5a7` | [打开](https://drive.google.com/file/d/1CeHVWsh277Ju4yfqGHzKZXw1E8n0ZsVp/view?usp=drivesdk) |
| `RainPool-01-02.mp4` | 前两幕连看 | `16ptjRLiqVwJujL60JCMl0pK-K7TMB3cn` | `22641155` | `9d6e7e6eb5a5dc89962f36291313bfe9` | [打开](https://drive.google.com/file/d/16ptjRLiqVwJujL60JCMl0pK-K7TMB3cn/view?usp=drivesdk) |
| `RainPool-02.mp4` | 第二幕（带字幕） | `1CLMJfFR6obTbYeGiBC37rNPCgol7Fmac` | `14209564` | `f5eaf7465e89af4ecf6ab6c445d6204d` | [打开](https://drive.google.com/file/d/1CLMJfFR6obTbYeGiBC37rNPCgol7Fmac/view?usp=drivesdk) |
| `RainPool-01.mp4` | 第一幕（带字幕） | `1JuQGh387z1yn20YjD0dhuCsE_YQ6q5hQ` | `9461401` | `f8f3a56ca9f654c6947b2a3a1b80a9a6` | [打开](https://drive.google.com/file/d/1JuQGh387z1yn20YjD0dhuCsE_YQ6q5hQ/view?usp=drivesdk) |
| `RainPool.mp4` | Blender 有声预演总版 | `1l3QSTx4vGPXa953B20KEoyrjXLzw09Bp` | `24199604` | `44b7a34d2f675f43c73d80430e478559` | [打开](https://drive.google.com/file/d/1l3QSTx4vGPXa953B20KEoyrjXLzw09Bp/view?usp=drivesdk) |
