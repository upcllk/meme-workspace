# 审片与质量核验记录 v7（导演剪辑精修版 `166.85s`）

- **最终成品**：`out/naiwa-epic-full.mp4`
- **编码与时长实测**（`ffprobe`）：`1920x1080` · `H.264 (High)` · `30 fps` · `5006` 帧 · `166.866667s` · `AAC 48000 Hz stereo` · `50,990,933` 字节（`2,444,631 bps`）。
- **自动化体检（`npx --yes hyperframes@0.9.52 check --json`）**：
  - `ok: True`，`lint: 0 errors, 2 warnings`
  - `runtime`: `0 errors`
  - `layout`: `0 errors`
  - `contrast`: `0 errors`
  - `audio`: `0 errors`
  - `craft`: `0 errors`（`17` 条非阻断提示 warning）
- **声音客观测量（`npx --yes hyperframes@0.9.52 audio out/naiwa-epic-full.mp4 --json`）**：
  - 注：由信号工具测算，未人工耳听。
  - `lufsIntegrated`: `-12.2 LUFS`，`lufsShortTermMax`: `-10.4 LUFS`
  - `samplePeakDb`: `-1.4 dB`，`truePeakDb`: `-1.3 dB`
  - `clipping.count`: `0`（`firstAt: null`，全片零削波）
- **成片抽帧与 v7 专项核验**：
  - 已直接从最终 rendered v7 成片抽取并逐帧目检 `85.0s`、`88.8s`、`107.6s`、`109.2s`、`111.5s`、`113.5s`、`115.2s` 画面：
    - `85.0s / 88.8s`（`S12`）：彻底删除生硬提纲卡片与文字清单，重构为左翼暴雨夜推镜画框 + 斜向雨雾光泽（`.rain-sheen`），配右翼简洁诗意主标题（“窗内是被怀抱的正版 / 窗外是寻找归处的孤影”）及 `2×2` `.memory-quad` 考据档案拼图按叙事顺序点亮，画面干净富有电影呼吸感。
    - `107.6s / 109.2s / 111.5s / 113.5s / 115.2s`（`S14B`）：6 位专精 UP 以 **`0.13s` 极速步长**迅速集结完毕（`107.6s` 时 6 张卡片已全部入画），随后在压缩至 **`1.70s` 轮播周期**（组内 `0.08s` 错峰 / `0.20s` 翻页）下连续完成 **6 轮（共 36 张真实核验作品封面）**高频闪回，全部封面主题与对应 UP 匹配且无破损/偏题素材。
