# Meme Workspace 协作规则

本工作区为 meme 相关项目提供统一入口。根仓库维护工作区级说明、索引和配置；各项目软链接指向独立 Git 仓库，代码、提交和项目专属规则均归各自仓库管理。

## 语言与规则入口

- 默认用中文沟通、编写文档和 Git 提交信息；代码标识符、命令及必要技术术语保持原样。
- 开始项目任务前先检查工作区及目标仓库的 Git 状态，保护已有改动，不覆盖或混入无关文件。
- 修改 `pig-pet-mac/` 前，先阅读该项目的 `AGENTS.md`（如果存在）和相关文档；具体项目规则优先约束该项目。
- 软链接仅为本机开发入口。不得将链接目标中的源代码复制到根仓库，也不得将个人绝对路径写入通用项目文档或 workspace 配置。
- 工作区根目录暂不维护独立素材库或 `assets/` 目录；项目代码和项目素材留在各自项目中。角色生成 Skill 所需参考图及说明保留在各自 Skill 内。

## Git 与自动提交

- 每次任务完成后，检查变更范围和验证结果；对于本任务产生且验证通过的文件，自动创建聚焦的 Git commit，无需另行询问。
- 提交前复查 `git status` 和 `git diff`，只暂存本任务改动，不包含用户既有修改、未跟踪文件或本地配置。
- 根仓库的提交只包括工作区说明、索引及共享配置。项目代码改动应在对应链接目标的独立 Git 仓库中提交，不能用根仓库提交代替。
- 若任务未完成、验证失败、改动范围有歧义，或目标仓库有无法安全区分的既有改动，先停下并说明情况，不提交不确定内容。
- 不自动推送、部署、改写 Git 历史或执行其他外部发布操作。

## 问题记录与经验沉淀

- 处理缺陷、故障或排查任务时，记录可复用的问题与结论：触发条件、影响范围、证据、根因（仅在证据支持时）、修复或规避办法、验证方式及未解决事项。
- 根工作区的共享问题记录放在 `docs/issues/`，按主题或日期组织，并维护目录索引；单一项目专属的问题记录在对应项目仓库，遵循其规则。
- 仅记录已观察到的事实和有依据的结论，明确假设、证据缺口与待确认项。普通问答或未完成调查不伪装成已结案问题。
- 每个有价值的问题在任务完成时自动整理沉淀并随本次改动提交；无需等用户提醒。若没有新增、可复用的问题结论，不创建空记录。

## ComfyUI 本机开发与模型环境

- 本机安装了 ComfyUI Desktop，核心运行时与模型环境规范如下：
  - **核心主程序根目录**：`E:/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI`
  - **合法 Python 解释器**：必须使用内置虚拟环境 `E:/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe`（包含 PyTorch 2.x 与 CUDA），严禁调用外层仅用于引导的 `standalone-env/`。
  - **模型存储分工**：
    - 主模型目录：`E:/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/models/`（含 `diffusion_models/`, `checkpoints/`, `loras/` 等）。
    - 外部挂载目录：`E:/AI/ComfyUI/`（Desktop 前端程序安装包与 `extra_model_paths.yaml` 挂载的外部大模型）。
- **独立启动 ComfyUI**：复用 Desktop 共享模型时，按 `%APPDATA%/Comfy Desktop/installations.json` 中的安装目录匹配实例 ID，通过 `--extra-model-paths-config` 加载 `%APPDATA%/Comfy Desktop/instance-model-paths/<实例ID>.yaml`。不写死实例 ID，不修改生成的 YAML。提交 Tela H3 双采样前，先从目标端口的 `/object_info` 核对两份加速 LoRA 和 3D 放大权重，列表为空时先查路径。详见[启动与核验步骤](docs/issues/2026-12-23-comfyui-独立后端加载-desktop-共享模型.md)。
- **国内镜像与直连规范**：
  - Hugging Face 模型下载必须通过 `HF_ENDPOINT=https://hf-mirror.com` 并设置 `NO_PROXY=*`，清除所有代理环境变量，避免 TUN 拦截造成假死。
  - pip 依赖安装默认使用阿里云镜像 `-i https://mirrors.aliyun.com/pypi/simple/`。
- **模型下载优先使用专用技能**：遇到模型下载与依赖部署任务时，统一调用 `.agents/skills/comfy-model-downloader/` 技能。

## 软链接初始化

本机默认链接为：

```text
pig-pet-mac -> /Users/xu.liu9/code/work-fish/pig-pet-mac
```

首次克隆或链接失效时，在工作区根目录运行以下命令；如仓库实际位置不同，替换成正确的本地 Git 仓库根路径：

```bash
ln -s /path/to/pig-pet-mac pig-pet-mac
```

创建前确认同名路径不存在，避免覆盖真实文件或目录。链接建立后核验目标可访问，并用 `git -C pig-pet-mac rev-parse --show-toplevel` 确认其独立仓库根目录。

## 角色设定与知识库沉淀

- 生成或选用角色素材前，先查[角色档案](docs/characters/index.html)核对版本与视图。新增、修改、移动或删除素材后，按[更新说明](docs/characters/README.md)重建并校验索引。
- 奶娃 / 奶蛙（Milk Frog，语音识别常误作“乃琳”）的设定、考据和家族资料统一维护在[奶蛙档案](docs/naiwa/README.md)。视频模型只有一个角色参考位时，使用[通用设定图](docs/naiwa/references/general/奶蛙通用设定图.png)。多参考位按需补充手、足、眼、嘴细节。首帧使用实际场景画面。
- 工作区在 [`Gemini-chan Universe/`](Gemini-chan%20Universe/README.md) 维护 Gemini 娘原创 AI 短视频子项目（现行基线位于 `docs/bible/`，MJ 宇宙调研参考位于 `docs/references/`，演进记录位于 `docs/archive/`）；进入或修改该子项目前先阅读 `Gemini-chan Universe/AGENTS.md`。原 `docs/gemini_chan_universe_bible.md` 仅保留迁移索引。

## Agent Skills

- 本工作区的所有 Agent Skill 都是项目级，统一放在根目录 `.agents/skills/<skill-name>/` 并随根仓库维护；不将本工作区 Skill 安装或链接到用户级 `~/.agents/skills/`。
- 角色生成 Skill 使用的图片素材和说明文件必须保存在各自的 Skill 文件夹内，不跨项目引用图片路径。
- 修改 Agent Skill 前，检查根仓库 `.agents/` 的现有文件和 Git 状态，避免覆盖已有改动。

## 完成交付

- 说明实际改动、验证结果、提交所在仓库和提交号。
- 文档变更至少检查链接和路径是否有效，并执行受影响仓库的 `git diff --check`。
