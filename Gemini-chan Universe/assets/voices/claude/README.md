# Claude 娘固定音色 v1

后续对白默认本地离线合成。语气温柔、略有迟疑，提醒别人时仍然过分礼貌。

- [固定母音](claude-ref-v1.wav)取自 EP03 S09 第 12 句，Fish Audio「理智书卷克劳德」原声，24 kHz 单声道。每次都从这份母音开始，避免连续克隆造成漂移。
- 参考文本为「那个，公司规定午休不能超三十分贝，再出声司凤老板就要扣我们的滚木年终奖了。」
- [已认可的本地试音](claude-local-v1.wav)为「那个，能不能麻烦你们小声一点？隔壁的同事已经醒了两次了。」

## 离线生成

在已缓存模型的 MLX 环境中设置 `HF_HUB_OFFLINE=1` 和 `TOKENIZERS_PARALLELISM=false`。用 `mlx_audio.tts.utils.load_model` 加载 `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit`。每句调用前执行 `mx.random.seed(7)`，其中 `mx` 为 `mlx.core`。

```python
model.generate(text=新台词, ref_audio="claude-ref-v1.wav", ref_text=参考文本,
               lang_code="zh", temperature=0.65, max_tokens=240)
```

从本目录运行，遍历返回的音频片段并按返回采样率保存。长对白分句生成。验收时对听母音和试音，检查开头的迟疑、气声和句尾收音。
