# Updream `vidu-q4` `ref2v` 多条参考音频报 `INTERNAL_ERROR`（单条合并音频可通过）

## 现象

2026-12-26 在 `EP03｜午休10分钟感官谋杀`（`vidu-q4` · `manual` · `ref2v` · `540p`）测试时：
- 同镜挂 **2 条** Fish Audio MP3 参考音频（含 `<3s` 短句，如 `2.46s` + `2.09s`、`2.59s` + `5.15s`），每次提交约 **10 秒**、卡在 **`progress: 20`** 稳定失败，返回脱敏错误：
  - `error_code: "INTERNAL_ERROR"`
  - `error: "生成失败，请稍后重试"`
  - `reason_code: null` / `provider_error_code: null`
- 同一镜（`S03` 无任何敏感词）在 **aud: 2** 下连续失败 5 次，去掉参考音频（**aud: 0**）后第 1 次即通过，容易被误判为提示词敏感词拦截。

## 对照结论

| 测试节点 | 提示词 | 参考图 | 参考音频 | 结果 |
| --- | --- | --- | --- | --- |
| `S02`（前 3 次） | `扎啤吧…` | 2 张 | **2 条 MP3**（`2.46s` + `2.09s`） | `failed`（`INTERNAL_ERROR`, `progress: 20`） |
| `S02`（第 4 次） | `渣皮吧…` | 2 张 | **0 条** | `success` |
| `S03`（前 5 次） | `写周报呢…`（无敏感词） | 2 张 | **2 条 MP3**（`2.59s` + `5.15s`） | `failed`（`INTERNAL_ERROR`, `progress: 20`） |
| `S03`（去连线后） | 同上 | 2 张 | **0 条** | `success` |
| `S03` 单合并 WAV 测试 | 同上 | 2 张 | **1 条合并 WAV**（`7.95s`, `44100Hz` 单声道 `pcm_s16le`） | **用户实测通过** |

> 严谨边界说明：对照中同时把「2 条 MP3（含 `<3s` 短句）」改成了「1 条合并 WAV（`7.95s`）」，尚未单独拆测「2 条 `>3s` WAV」或「1 条 `<3s` MP3」。当前工程实践以 **「同镜只挂 1 条合并音频」** 为安全铁律。

## 顺带踩到的两个前端/CLI 坑

1. **`updream node create --model` 只写顶层 `model_name`**：网页端面板实际读取 `node_config.params.model`、`videoRouteSelectionMode`（设为 `"manual"`，否则回退「智能识别」`"smart"`）、`activeTab`、`generateType`、`aspectRatio`、`resolution`、`paramValues`、`ref_audios`、`ref_images`。创建节点后需同步写齐 `node_config` 并回读核验。
2. **网页端仍可能把 `is_reference=false` 的 `audio -> video` 连线注入请求**：在 `S03` 已经通过 CLI 清空 `params.ref_audios` 且将连线设为 `is_reference=false` 后，刷新网页重试仍上报了 `aud: 2`；**彻底删除 `audio -> video` 连线**并刷新后才真正变成 `aud: 0`。

## 固定解决办法

- 需要给 `vidu-q4` `ref2v` 传参考音频时，先用 `ffmpeg` 将同一镜的多句干声按自然气口（如 `0.18s–0.35s`）拼接为 **1 条单声道 `44100Hz` `pcm_s16le` WAV** 再上传挂载，每镜仅保留 **1 条** `audio -> video` 连线。
- 遇到 `progress: 20` + `INTERNAL_ERROR` 时，先查 `generation_history` 里实际提交的 `reference_audios` 数量，不要第一时间误判为敏感词。
- 本集 `S02`/`S03`/`S06A`/`S06B` 合并 WAV 存放在 `Gemini-chan Universe/episodes/ep03/audio/merged/`。
