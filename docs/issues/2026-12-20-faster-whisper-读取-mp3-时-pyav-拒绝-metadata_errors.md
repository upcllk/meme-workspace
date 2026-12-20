# 2026-12-20 faster-whisper 读取 MP3 时 PyAV 拒绝 metadata_errors

## 1. 现象与触发条件
本地 faster-whisper 1.2.1 向 PyAV 19.1.0 传入 MP3 文件路径时，在首次 transcribe 调用的音频解码阶段报错。

## 2. 影响范围
在这组版本下，依赖内置文件解码的批量试音核对无法继续。未观察到原始 MP3 损坏。

## 3. 证据链条
faster_whisper.audio.decode_audio 调用 av.open(input_file, mode="r", metadata_errors="ignore")，报 TypeError，open() got an unexpected keyword argument metadata_errors。FFmpeg 可独立解码相同文件。

## 4. 根因分析
当前安装的 av.open 不接受调用方提供的 metadata_errors 关键字。未验证其他版本的兼容边界。

## 5. 解决与规避措施
以 subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-ar","16000","-ac","1","-f","f32le","-"]) 取原始 PCM 字节，再将 numpy.frombuffer(data, dtype="<f4") 得到的一维数组直接传给 model.transcribe。无需更改原文件或安装环境。

## 6. 验证结果与未决事项
用相同本地模型读取改为数组输入的 19 条配音，合并转写覆盖全部台词。识别结果有同音字差异，不替代人工听审。