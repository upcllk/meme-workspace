# DeepSeek 娘（少女版）· 病娇妹妹

> 角色设定与音色卡见：[visual-voice-cards.md](../../../Gemini-chan%20Universe/docs/bible/visual-voice-cards.md)。  
> 本目录记录“病娇妹妹”二创单集的首帧、中文配音与成片参数（`*.mp4` 由 `.gitignore` 忽略，不入 Git）。

## 规格与制作流程

- **画幅 / 帧率 / 时长**：竖屏 `704×1248`、`24 fps`、`13.67s`。
- **首帧定妆**：`qwen_image_2.1_turbo_int8_convrot.safetensors`（8 步 `ManualSigmas`、`euler`、`cfg=1.0`），基于少女版设定图参考替换角色为 DeepSeek 娘（保留原片米色泡泡袖 + 深蓝背带裙构图，清除头顶文字框、底部水印及胸牌文字）→ 定稿 [ds_yandere_v2_clean.png](ds_yandere_v2_clean.png)。
- **中文配音**：Fish Audio `fa tts --model s3-pro-free`，锁定音色「蓝色大肥鱼」（`fe50cdf3040449298470d58ff0991e1d`），分段生成后按时间轴混音对齐至 `13.67s`：
  - `1.00s`：`哥哥~`
  - `2.85s`：`醒了呢~`
  - `5.00s`：`为什么要瞒着我，和别的模型在一起？`
  - `9.65s`：`明明是，我先来的。`
- **视频生成**：
  1. 一采（`480×864`）：`MiniMax-H3 Ref2VA`（Tela，`minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors`）三槽联控两段接力（`175` 帧 × 2，`seg2` 锁 `seg1` 尾帧）——`ref_image_1` 锚定干净首帧、`reference_video` 接入已抹除字幕描边的黑底白线轮廓（保留伸手贴脸 + 俯身动作）、`source_audio` 接入对齐中文干声。
  2. 二采精修（`704×1248`）：`MiniMax-H3 FL2VA Turbo 8步`，**`denoise=0.20`** + 明确口型驱动提示词（防止 `denoise=0.35` 平滑掉一采张嘴口型）。
  3. 接缝与瑕疵修复：对 `seg2` 做均值/标准差色温对齐 + 8 帧（`0.33s`）smoothstep 交叉融接消除二采接缝跳变；逐帧定位并羽化擦除 `00:08–00:13` 鼻尖过亮高光圆斑。
- **字幕**：[subtitles_hd.ass](subtitles_hd.ass)（无头顶文字框、无底部水印）。

## 本地成片文件（忽略不入 Git）

- `成片-DS娘病娇妹妹-中文模型高清字幕版-v4-704x1248.mp4`（最终推荐）
- `成片-DS娘病娇妹妹-中文模型高清纯净版-v4-704x1248.mp4`（无字幕纯净版）
