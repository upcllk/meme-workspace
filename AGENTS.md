# Meme Workspace 协作规则

本工作区统一管理 meme 相关子项目、知识库与项目级 Agent Skills。根仓库直接跟踪 `Gemini-chan Universe/`、`MJ-Universe/`、`naiwa-epic/`、`docs/`、`.agents/`；`naiwa-pixel-mv/` 为根仓库忽略的本地独立 Git 仓库。

## 沟通与改动边界

- 默认使用中文沟通、写文档和写提交信息；代码标识符、命令及必要技术术语保持原样。
- 开始任务前先检查目标仓库的 `git status`，保护已有改动，不覆盖或混入无关文件。
- 进入或修改子项目前先阅读其 `AGENTS.md` 或 `README.md`（如有）；子项目规则优先。
- 文档中只使用相对路径或标准环境变量，不写入本机绝对路径或真实用户名。

## Git 与提交时机

- 仅在一个完整工作全部完成且验证通过后，创建一次聚焦的本地 Git commit，无需另行询问。工作过程中的阶段性修改、样稿和迭代暂不提交。
- 提交前检查 `git status` 与 `git diff`，只暂存本任务改动，不包含已有未跟踪文件或无关修改。
- 根仓库与独立子仓库（如 `naiwa-pixel-mv/`）分开提交，不混入对方改动。
- 若任务未完成、验证失败、改动范围不清，或存在无法安全区分的既有改动，停下说明，不提交不确定内容。
- 不自动 `push`、部署或改写 Git 历史。

## 子项目与知识库

- **角色档案**：生成或选用角色素材前先查 [角色档案](docs/characters/index.html)；增删改素材后按 [更新说明](docs/characters/README.md) 重建并校验索引。
- **AI 娘少女版表情板**：11 位 AI 娘的少女版动作设定板与专属六格表情板（`characters/<角色>/teen/<角色>-少女版表情板-v1.png`）分开存放。生成远景/群像用动作设定板；近景情绪戏、双人互动特写按需加挂对应表情板（或裁切单格）。**禁止将其他角色的表情板作为构图垫图**（会导致脸型与动作克隆换头），也勿把 6 格表情拼进全身设定图。
- **少女版表情设计**：六格表情板用于校准角色的面部特征和表演幅度，允许根据情境创造六格之外的新表情。编写生图提示词时，说明角色刚经历了什么，再按景别写清视线落点、眉眼变化、嘴唇开合与嘴角形状，以及配合的手势和身体重心。系列图逐张检查人物反应，避免重复使用睁眼张嘴笑。
- **角色冷归档**：各角色主说明文档（如 `docs/naiwa/README.md`、`MJ-Universe/characters/<角色>/README.md`）只保存基准设定、外观/人设、梗库与固定音色等稳定信息；节目、单集、视频成片参数、剪辑版本、抽帧验收与生成记录一律放入对应主题子目录 `README.md` 或 `episodes/`，不混入角色主档案。
- **大视频云盘归档**：`*.mp4` 等大体积视频由 `.gitignore` 忽略不入 Git；终版定稿按需上传至 Google Drive `meme-workspace/<子项目>/episodes/<节目>/`（默认不开启公开分享），校验远端大小与 MD5/哈希一致后，将 Drive 文件 ID、访问链接及字节数回写至对应节目 `README.md`（不写入角色冷归档主文档，不写本地绝对路径），且未获确认前保留本地原件。
- **奶蛙知识库**：维护在 [docs/naiwa/](docs/naiwa/README.md)。视频模型只有一个角色参考位时使用 [通用设定图](docs/naiwa/references/general/奶蛙通用设定图.png)；多参考位按需补充局部细节，首帧使用实际场景画面。
- **子项目入口**：
  - [Gemini-chan Universe](Gemini-chan%20Universe/AGENTS.md)（创作基线与禁令）
  - [MJ-Universe](MJ-Universe/README.md)（归档规范与梗库入口）
  - [naiwa-epic](naiwa-epic/AGENTS.md)（HyperFrames 合成与校验规则）
  - [naiwa-pixel-mv](naiwa-pixel-mv/README.md)（独立 Git 仓库，Remotion 预览项目）

## Agent Skills

- 工作区项目级 Skills 统一放在 `.agents/skills/<skill-name>/` 并随根仓库维护，不安装或链接到用户级 `~/.agents/skills/`。
- 角色生成 Skill 所需的参考图与说明保留在各自 Skill 目录内，不跨项目引用图片路径。

## ComfyUI 与模型环境

- 本机通过 ComfyUI Desktop 管理运行时与模型；主程序根目录和实例 ID 按 `%APPDATA%/Comfy Desktop/installations.json` 动态匹配，不写死盘符或实例 ID。
- Python 解释器必须使用目标实例主程序目录下的 `.venv/Scripts/python.exe`，不要使用外层引导用的 `standalone-env/`。
- 独立启动 ComfyUI 复用共享模型时，通过 `--extra-model-paths-config` 加载对应 `%APPDATA%/Comfy Desktop/instance-model-paths/<实例ID>.yaml`（不手改该文件）；提交 Tela H3 双采样前从目标端口 `/object_info` 核对加速 LoRA 与 3D 放大权重，详见 [启动与核验步骤](docs/issues/2026-12-23-comfyui-独立后端加载-desktop-共享模型.md)。
- 模型下载与依赖部署优先使用 `.agents/skills/comfy-model-downloader/`；下载遵循直连优先、失败再走可信镜像原则，pip 依赖默认可用阿里云镜像 `-i https://mirrors.aliyun.com/pypi/simple/`。

## 问题沉淀

- 遇到可复用的非平凡缺陷、环境或网络问题时，沉淀至 [docs/issues/](docs/issues/)（单一独立子仓库专属问题放该仓库内），并随本次改动一并提交。无新增价值时跳过。
