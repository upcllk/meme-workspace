# Meme Workspace

这里是 meme 相关项目的统一入口。各项目仍保留独立 Git 仓库；根目录 Git 仓库仅管理工作区说明、索引和配置，不收录链接目标中的代码。

## 项目

| 路径 | 说明 | Git 仓库 |
|---|---|---|
| [`pig-pet-mac/`](pig-pet-mac/) | Pig Pet Mac 桌面宠物项目 | 本机独立 Git 仓库 |

以上目录是本机软链接，Git 忽略，不会提交绝对路径或目标仓库文件。换机器或链接失效时，请按 `AGENTS.md` 中的说明重新建立链接。

工作区级 Agent Skills 位于 [`.agents/skills/`](.agents/skills/)，每个角色生成技能使用的图片素材和说明文件都保存在各自的 Skill 文件夹内；项目自身的规则仍以各仓库内的 `AGENTS.md` 为准。

工作区根目录暂不维护独立的素材库；项目代码和项目素材保留在各自项目中。

## 创作记录

- [一命速通 · 动作卡点剪辑](.agents/skills/one-life-edit/SKILL.md) 支持同曲换主题、群像选镜、原声停拍和按动作锚点复剪。
- [《一命速通天线宝宝》从灵感到双停拍定稿](docs/one-life-teletubbies.md) 记录选镜、动作卡点、原声停拍和复查方法，可供同曲剪辑参考。
- [弗雷尔卓德民谣：词库与二创构思记录](docs/freljord-folk-memes.md) 汇总五大母本词库、韵脚速查表、音频换词路线与《废儿飞》草稿。
- [Gemini 梗笔记 · 极其猫](docs/gemini-memes.md) 收录外号、口头禅、道具和二创出处，附[《极其猫的随波逐流》中文填词与逐句字数](docs/gemini-kaminomanimani.md)。

## 知识库与角色设定

- [**打开角色档案**](docs/characters/index.html) · [使用与更新说明](docs/characters/README.md)　统一检索五位 AI 娘、奶娃家族和小猪的设定、版本、表情、局部细节及镜头参考。可离线对照原图、添加备注并导出清单，素材留在各自项目中。

- [`docs/naiwa/`](docs/naiwa/)：奶娃 / 奶蛙（Milk Frog，语音/别名常作“乃琳”）知识库档案，沉淀身世起源、失传媒体考据、演化时间线、家族谱系与二创规范。支持随时查阅与持续增补。
- [`Gemini-chan Universe/`](Gemini-chan%20Universe/README.md)：Gemini 娘原创 AI 短视频创作子项目（根仓库跟踪），内含 v0.5 正式基线（词库、五位 AI 娘人设矩阵、纯单元剧规则）、MJ 宇宙调研参考、历史演进日志、单集模板与共享素材目录。

## 使用

用 VS Code 打开 [`workspace.code-workspace`](workspace.code-workspace)，即可在一个窗口查看工作区说明与 Pig Pet Mac 项目。进入或修改项目时，先阅读该项目自己的 `AGENTS.md`（如有），并在该项目的 Git 仓库内完成代码变更和提交。

通用协作、自动提交和问题沉淀规则见 [AGENTS.md](AGENTS.md)。
