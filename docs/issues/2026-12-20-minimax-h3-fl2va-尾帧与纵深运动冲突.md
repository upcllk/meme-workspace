# 2026-12-20 MiniMax H3 FL2VA 尾帧与纵深运动冲突

## 1. 现象与触发条件
EP01 S07 要求人物向远处消失，实测约 4 秒已跑远，4.5 秒回身，5 秒回到近景。

## 2. 影响范围
首尾帧约束下的连续远离镜头动作。

## 3. 证据链条
尾帧画的是近景回头。统一缩放至 216×384 后，末帧与参考尾帧的 RGB 平均绝对误差为本地 14.06、云端 35.13（0–255）。云端末帧仍为远景。

## 4. 根因分析
提示词和尾帧的终态明确冲突。模型将尾帧设在最后一帧，折返与该约束吻合，尚未通过更换尾帧隔离因果。

## 5. 解决与规避措施
复跑时将两张关键帧放入 ComfyUI 的 input 根目录，按 API 格式提交下方工作流。已绕过原 512 方形拉伸，编码器类型由 wan 调为 minimax。若以跑远为目标，建议改用远景尾帧，尚未验证。

## 6. 验证结果与未决事项
RTX 4070 Ti 12GB，--lowvram --reserve-vram 1.5，480×864，124 帧，24 fps，25 步，种子 1。执行成功 646.23 秒，AAC 32 kHz。启动时提示 ImportError: PatchTritonVAE requires triton (pip install triton, or triton-windows)，本图使用 VAEDecode 成功，无需安装。

[API 工作流](../../Gemini-chan%20Universe/episodes/ep01/S07.api.json) · [本地成片](../../Gemini-chan%20Universe/episodes/ep01/clips/S07_local_minimax_h3_fl2va.mp4) · [同时间抽帧对比](../../Gemini-chan%20Universe/episodes/ep01/clips/S07_compare.jpg)
