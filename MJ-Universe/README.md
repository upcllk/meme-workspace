# MJ 宇宙（MJ Universe）

本目录用于归档 **MJ 宇宙** 相关角色设定图、参考素材、音频与短视频分镜资产（与之前的 `Gemini-chan Universe/` AI 娘系列分开独立管理）。

## 参考 Wiki 与梗库

编写剧本、台词、核对角色关系或查梗时，优先参考以下资料：

- **MJ Universe Wiki（GitHub 开源词条与梗库）**：https://github.com/merlinyan05/mj-universe-wiki
- **MJ 宇宙在线百科 / 站点**：https://www.snakegame.com.cn/mj-universe/

## 角色目录

| 角色 | 说明 |
| :--- | :--- |
| [灭霸](characters/灭霸/README.md) | 终局铠甲与蓝白校服设定图、深夜 ASMR 助眠素材、蓝白校服晨间广播体操首帧图 |

## 归档规范

- 文档中只使用相对路径，不写入本机绝对路径或真实用户名。
- 设定图放在 `characters/<角色>/设定图/`，衍生主题素材按主题分子目录存放（如 `ASMR/`、`广播体操/`）。
- **媒体分层规则**：
  - **图片**（设定图、首帧图、关键帧等）：直接提交到 Git 保存。
  - **视频等大文件**（`*.mp4` / `*.mov` / `*.webm` / `*.mkv` / `*.avi`）：通过仓库 `.gitignore` 忽略，**不提交到 Git**，无需额外上传云盘。
  - **元数据记录**：在对应角色或主题的 Markdown 文档里记录文件名、分辨率、时长、生成模型/关键参数与提示词摘要。
- 新增角色或素材后，请同步更新对应角色的 `README.md` 与本目录索引。
