# 项目导演技能分工

本工作区按任务选择模块。做 Gemini 娘时从 [gemini-universe-writer](gemini-universe-writer/SKILL.md) 进入，先读项目真源。复审时各模块只提供自己负责的检查结果，由主技能合成一份逐镜意见。无需把七份指令拼成一个提示词。

| 任务 | 使用入口 | 对 EP01 的检查 |
| --- | --- | --- |
| 情节能否连起来 | [comfy-director-project](comfy-director-project/SKILL.md) | 遮掉解释后能否复述乘客为什么认怂 |
| 逐场修剧本 | [script-design](script-design/SKILL.md) | 台词和动作有没有改变人物处境 |
| 看人和道具 | [character-design](character-design/SKILL.md) | 铁盆、计算器、手机、左右手和声线 |
| 分镜站位 | [storyboard-design](storyboard-design/SKILL.md) | 后排乘客能否摸到后门按钮，首尾位置能否接上 |
| 镜头取舍 | [storyboard-shot-design](storyboard-shot-design/SKILL.md) | 每个特写新交代了什么，何时该推、该停或切反打 |
| 转成生成提示 | [prompt-engineering](prompt-engineering/SKILL.md) | 谁说、谁动、时长、参考图、唯一动作终点 |
| 试片剪辑 | [edit-assembly](edit-assembly/SKILL.md) | 气口、动作声、死寂、镜头余量和剪掉的内容 |

动画演出按[逐镜设计](storyboard-shot-design/SKILL.md)选视点，再用[动态分镜与律表](storyboard-design/references/timing.md)核时。剪辑沿用同一份镜号和切点记录。

## 同一环节有不同建议时

- 以用户已确认的剧情、预算、音色和本项目[制作流程](../../Gemini-chan%20Universe/docs/bible/production-pipeline.md)为准。公开技能中的示例、工具名、镜头数、迭代次数和参考素材上限均为方法参考。模型可选参数以当前操作配置为准。复审不自动提交生成、不上传、不改定稿。
- 剧本只保留一份定稿。用[复审表](gemini-universe-writer/references/storyboard-review.md)标注建议和缺镜。单元剧按笑点收尾，无需套用通用的冲突化解段落。
- 按实测对白、动作和气口定剪辑时长。5–15 秒是外部技能举例，不能当作模型最短时长。新分镜开头保留 1.0–2.5 秒铺垫，同一镜内的反打不重复铺垫。精确停顿在剪辑里做，不依赖提示词。
- [配音指南](gemini-universe-writer/references/audio-generation.md)决定默认声线和试听方式。先听模型原声，大致同步即可。允许用真实动作和听者反应衔接对白，换声要保留环境与动作音效。未经确认不换平台、不批量重试。独立的 ComfyUI 作业流程仅在用户选择该流程时使用。
- 复审优先列出影响理解或连续性的问题。两个模块意见相反时，写清各自适用条件，给出一条推荐和验证办法。未拍到的镜头标为缺镜，勿把分镜建议描述成已拍成片。

## 来源与本地适配

- [AI Director Skills](https://github.com/sjh00/ai-director-skills/tree/5d9d8dfaa9dfbffe401b443759980695fdda7474) 的五个模块，以及提示词模板和示例。该版本根目录未见独立许可文件。
- [Storyboard Shot Design](https://github.com/nolanx-ai/nolanx.ai/tree/973671342926c23d563424fd0fa9401d1cc1733b/skills/storyboard-shot-design) 保留[上游许可](storyboard-shot-design/LICENSE)。将上游 tags 和 agents.allow 移入 metadata，以兼容本地技能校验。
- Comfy Director 来自本机已有副本，项目名增加 `-project`，避免与全局同名。原始文件 Git blob 为 `b758cbf8287c0b3896f39567e63a5ce8db92b0b1`。专用执行依赖 comfy 和 comfy-debug 仍由本机全局提供，纯审稿无需启动服务。
- 安装时核对源文件后统一 Markdown 行尾，补充项目适用范围。上述入口保存在根仓库，未更改全局安装。
