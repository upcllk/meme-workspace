# naiwa-epic（HyperFrames 视频项目）

继承根目录 [`../AGENTS.md`](../AGENTS.md)。本目录为 [HyperFrames](https://hyperframes.heygen.com) 合成项目（固定版本见 `package.json`）。

## 常用命令

```bash
npx hyperframes preview --background  # Agent 预览（完成后用 preview --stop 关闭）
npx hyperframes preview --status
npx hyperframes preview --stop
npm run check                         # lint + runtime + layout + motion + contrast
npx hyperframes snapshot --at 1,3,5   # 抽帧检查
npm run render                        # 渲染 MP4
npx hyperframes docs <topic>          # data-attributes / gsap / compositions / rendering / troubleshooting
```

- 不要用 `npm run dev` 代替 `preview --background` 做 Agent 交接预览（会话结束会断连）。
- 每次修改 `.html` 合成后，必须跑 `npm run check` 并用 `snapshot` 检查改动时刻的画面。
- 文档索引：`https://hyperframes.heygen.com/llms.txt`。

## 目录结构

- `index.html` — 主合成（根时间轴）
- `compositions/` — 子合成（通过 `data-composition-src` 引用）
- `meta.json` — 项目元数据
- `assets/` — 静态素材

## 渲染硬规则

1. 所有定时元素都需要 `data-start` 和时长；视觉定时元素加 `class="clip"`。
2. 每个合成在 `window.__timelines` 注册一个暂停的根时间轴；挂在其下的子时间轴不能 `paused: true`。
3. 带声视频保留 `data-has-audio="true"` 且不设 `muted`；静音素材设 `muted`；BGM/旁白/替换音轨用独立 `<audio>`。
4. 子合成使用 `data-composition-src="compositions/file.html"`。
5. 只用确定性逻辑：禁用 `Date.now()`、未种子化 `Math.random()`、渲染时网络请求。
6. 修改合成前优先阅读对应 HyperFrames Skill（如 `/hyperframes`、`/media-use`）。
