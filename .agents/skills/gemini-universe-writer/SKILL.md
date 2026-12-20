---
name: gemini-universe-writer
description: 为 Gemini-chan Universe 原创 AI 短视频项目编写、评审或打磨单集剧本与分镜。基于 v0.5 正式基线、MJ 宇宙校园真实硬字幕语料与剧本组织方法论，严守淘汰词黑名单、词性语法槽位、角色防撞型边界与 Fish Audio 语气标签规范。
---

# Gemini-chan Universe 剧本创作技能

## 何时使用
- 为 `Gemini-chan Universe/` 策划、编写、改写或审核单集剧本（`episodes/epXX/script.md`）与分镜表（`storyboard.md`）。
- 需要对照 MJ 宇宙校园 / 司凤校园真实台词手感、词性槽位或节奏结构做台词去“套梗”打磨时。

## 必读真源（按优先级）
1. `Gemini-chan Universe/docs/bible/usage-dictionary.md`：**唯一严格口语用法字典**（真实谐音、词性槽位、真人短句、禁区反例与三档裁定；含 `扫码` 人物前缀、`范大勤`=千问、`XX去哪了` 群像收尾及 6 个短脆活阎王句式）。
2. `Gemini-chan Universe/docs/bible/lexicon.md`：总纲、魔性词音画触发规范与完整**淘汰词黑名单**。
3. `Gemini-chan Universe/docs/bible/characters.md`：五位 AI 娘人设矩阵与防撞型边界。
4. `Gemini-chan Universe/docs/bible/rules.md`：纯单元剧结构、5 条喜剧铁律、配音与剪辑 3 条铁律。
5. `Gemini-chan Universe/docs/bible/visual-voice-cards.md`：社区原设底图锚点、Fish Audio 音色 ID 与 `[...]` 语气标签速查。
6. `Gemini-chan Universe/docs/bible/production-pipeline.md`：标准化 6 步制作流程（SOP：默认输出生图提示词与参考图路径，不批量烧 agy 生图额度）。
6. 本技能参考文档：
   - [`references/script-structure.md`](references/script-structure.md)：剧本组织、真实痛点嫁接、去“套梗”与节奏模板。
   - [`references/mj-subtitles-corpus.md`](references/mj-subtitles-corpus.md)：23 集《司凤校园》《MJ宇宙校园》Whisper 真实字幕语料与词频统计。

## 硬性创作门禁
1. **黑名单零容忍**：严禁使用 `lexicon.md` 中「已明确淘汰」的任何词。
2. **语法槽位必须正确**：写台词前核对词性（如 `尼美舒利` = “你妈死了”独立爆粗短句，**纯谐音直念，禁贴药盒花字，禁作形容词**；`滚木` 只用于 `滚木辣条` / “整了个滚木”，**禁硬造“冻成滚木”等伪比喻**；`这下玩大了` 只放在**真正物理/局面失控**那一秒；`别问，问就是免费版` 须在对方追问“为啥/凭啥”后甩出；`电子香` 偏生僻已移出高频）。
3. **MJ 黑话优先放在 AI 娘嘴里**：让精致二次元 AI 娘顺嘴说粗粝黑话，而不是全塞给路人；**80% 以上台词必须是正常生活大白话**，严禁列清单硬塞梗。
4. **主角必须占主导话量**：Gemini 娘单集应占 **55%–65%** 以上台词量，允许在“**微笑歪理客服腔**”与“**接地气暴躁老哥直球**”之间无缝切换（不要死锁全程礼貌温柔），绝不能写成只会接话的捧哏。
5. **魔性词禁止干念**：`咕噜米`（定格 0.5s + 歪发饰 + 音效）、`滋啦滋啦`（2 帧雪花噪点 + 电流声）、`拖进回收站`（抬手一划 + 咚 + 只甩半句“拖走咯”）。
6. **纯单元剧，断在最荒诞一秒**：不强加跨集固定关系，结尾无圆场、无升华、无罐头笑声。
7. **Fish Audio 语气标签**：新版使用英文半角方括号 `[...]`（如 `[cheerful polite customer-service smile, flat deadpan]`、`[pause]`、`<whisper>...</whisper>`）。

## 规则自动沉淀机制（必执行）
- 每当用户在审稿中**指出台词违和、词性错误、花字多余、角色失衡或夸赞某个精髓包袱**时，在改稿的同时**必须同步沉淀进**本 Skill（`SKILL.md` / `references/script-structure.md`）与 `docs/bible/lexicon.md`，避免下一集重犯同类错误。

## 交付自检清单
- [ ] 全片是否由 **1 个接地气的真实生活/社会痛点** 撑起，而非拼贴段子？
- [ ] Gemini 娘是否为绝对主控（话量 ≥ 55%，用“替你着想/让你赚了”式微笑歪理把人逼疯）？
- [ ] 每句台词念出来是否像真人在说话（短句、4–12 字为主）？
- [ ] 有无命中 `lexicon.md` 黑名单？有无词性错用 / 硬造比喻（如“冻成滚木”）？
- [ ] `尼美舒利` 是否干净直念（无多余药盒花字）？3 个魔性词是否严格绑音画触发？
- [ ] 结尾 `这下玩大了` 是否落在真正的失控瞬间？是否干脆断在最荒诞一秒？
