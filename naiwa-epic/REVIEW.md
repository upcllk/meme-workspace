# 审片与质量核验记录 v3（导演剪辑精修版 `166.85s`）

- **最终成品**：`out/naiwa-epic-full.mp4`
- **编码与时长实测**（`ffprobe`）：`1920x1080` · `H.264` · `30 fps` · `5006` 帧 · `166.866667s` · `AAC 48000 Hz stereo` · `42,978,259` 字节（约 `40.99 MB`）。
- **自动化体检（`npx --yes hyperframes@0.9.52 check --json`）**：
  - `lint`: `ok: True`（`0 errors`）
  - `runtime`: `0 errors, 0 warnings`
  - `layout`: `0 errors, 0 warnings`（已核对 `115.5s` 六宫格 UP 卡片与底部双行字幕间距安全无重叠）
  - `contrast`: `ok: True`（`0 errors`）
  - `audio`: `0 errors, 0 warnings`
  - `craft`: `0 errors`（仅存低级别小字号/叙事静默提示，无阻断错误）
- **声音客观测量（`npx --yes hyperframes@0.9.52 audio out/naiwa-epic-full.mp4 --json`）**：
  - 注：由信号工具测算，未人工耳听。
  - Track 5 改用由 `Naiwa.mp4` 切分的 `-14 LUFS / -2.5 dB TP` 完整狂笑乐段（`assets/audio/v3/laugh-complete-12s.m4a` 等 `4.5s–12.55s` 整段），`data-volume` 提升至 `0.60–0.90` 并与配乐 `0.68` 平衡叠加。
  - `lufsIntegrated`: `-12.2 LUFS`，`lufsShortTermMax`: `-10.4 LUFS`
  - `samplePeakDb`: `-1.4 dB`，`truePeakDb`: `-1.3 dB`
  - `clipping.count`: `0`（`firstAt: null`，全片零削波爆音）
- **成片抽帧与修订条目终审**：
  - 已从成片直接抽帧核验 `36.0s`、`44.5s`、`93.5s`、`115.5s`、`129.0s`、`135.5s`（`129s`《奶蛙学》必修第一册真实教材封面、`135.5s` 三校“流动奶蛙”真实纸板立牌、`115.5s` 6 位专精 B 站 UP 真实头像与百万系列封面、`36.0s` 全片唯一大型透明狂笑奶蛙、`44.5s` 无任何底栏文字的 8 格纯正奶蛙梗图）。
  - 已核查全部 `.html` 与 `SPEC.md`，`EspressoOcean`、`梗的知识`、`妙木山牛蛙仙人` 及 Q 版奶龙混淆素材已彻底清零。
