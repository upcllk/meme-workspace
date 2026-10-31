---
name: gemini-share-exporter
description: 当用户提供 Gemini 分享链接（如 https://share.gemini.google/xxxx 或 https://gemini.google.com/share/xxxx），并要求将其对话内容、插图解析并完整导出为 Markdown 文档和本地 assets 素材时使用。
---

# Gemini Share 对话导出与素材归档

将 Google Gemini 的公共分享链接完整解析并导出为规范的 Markdown 文档，同时将所有对话插图、用户附图以及后台真实生图提示词归档到本地 `assets/` 目录中。

## 适用场景与触发词

当用户提出以下需求时使用本 Skill：
- 提供 `https://share.gemini.google/<id>` 或 `https://gemini.google.com/share/<id>` 链接；
- 要求将 Gemini 分享对话转换为 Markdown 文档；
- 要求下载并保存 Gemini 对话中的图片或生成图素材；
- 要求提取 Gemini 图像生成模型底层的真实英文提示词（Imagen Prompts）。

## 核心机制与原理

Gemini 的网页端是单页应用（SPA），分享页面的主 HTML 仅包含外层骨架，对话正文与媒体并不直接烘焙在静态 HTML 内。本 Skill 通过以下链路实现稳定解析：

1. **短链解析与重定向跟踪**：
   - 用户提供的 `share.gemini.google/xxxx` 会自动跟随 HTTP 301/302 重定向至 `gemini.google.com/share/<share_id>`，从中提取出标准 `share_id`。
2. **底层 Batchexecute RPC 调用**：
   - 构造 Google 内部 RPC 请求：`rpcids=ujx1Bf`（即 `GetSharedConversation`）。
   - Payload 格式为 `[None, "<share_id>"]`，通过 POST 请求提交至 `https://gemini.google.com/_/BardChatUi/data/batchexecute`。
   - 双引擎保底：优先通过系统内置 `curl.exe` 处理 TLS/HTTP2 连接，若失败自动无缝回退至 Python `urllib`。
3. **图文占位符反查与映射**：
   - 模型回复正文中图片通常以 `http://googleusercontent.com/lmdx_content/...` 或 `http://googleusercontent.com/image_generation_content/...` 占位。
   - 解析模型元数据树（Candidate Metadata），反查出对应的真实高清原图链接（`https://lh3.googleusercontent.com/gg/...` 或外部来源图片）。
4. **底层生图提示词提取**：
   - 自动扫描模型元数据中包含 `imagen_default` 的生成节点，提取实际发送给生图模型的完整英文提示词（包含对参考图 `<IMAGE_0>`、视角、打光与材质的详细设定），并以折叠块方式呈现在对应轮次中。
5. **本地素材下载与路径替换**：
   - 多线程并发下载用户上传图与模型生成/引用图至本地 `assets/` 目录。
   - 将 Markdown 正文中的图片链接替换为相对路径 `assets/<filename>`，保证 Markdown 可离线独立渲染。

## 运行方式与命令

Skill 核心脚本位于：
`scripts/export_gemini_share.py`

### 基础用法

```powershell
python .agents/skills/gemini-share-exporter/scripts/export_gemini_share.py "https://share.gemini.google/YPWogavOvAdH"
```

默认行为：
- 在当前工作目录下以对话标题创建同名文件夹（例如 `./万圣节血夜屠夫奶娃角色生成/`）；
- 在该文件夹下生成 `万圣节血夜屠夫奶娃角色生成.md`；
- 在该文件夹下生成 `assets/` 目录并存放全部图片。

### 自定义输出位置

```powershell
python .agents/skills/gemini-share-exporter/scripts/export_gemini_share.py "https://share.gemini.google/YPWogavOvAdH" -o "docs/gemini-export"
```

### 参数说明

| 参数 | 简写 | 说明 | 默认值 |
| :--- | :--- | :--- | :--- |
| `url` | 无 | Gemini 分享链接（长链/短链）或原始 Share ID | 必填 |
| `--output-dir` | `-o` | 输出目录路径 | 对话标题目录 |
| `--file` | `-f` | 指定输出的 Markdown 文件完整路径 | `<output-dir>/<title>.md` |
| `--assets-name` | `-a` | assets 资源文件夹名称 | `assets` |
| `--workers` | `-w` | 图片下载并发线程数 | `5` |

## 输出结构示例

```text
<output-dir>/
├── <title>.md              # 导出的完整 Markdown 文档
└── assets/                 # 本地素材归档目录
    ├── turn_01_user_01.jpg  # 第 1 轮用户上传的参考图
    ├── turn_01_model_01.jpg # 第 1 轮模型生成的图片
    ├── turn_02_model_01.jpg
    └── ...
```

## Markdown 内容组织规范

导出的 Markdown 采用清晰的层次组织：
- **元数据 Frontmatter / 摘要**：包含原始分享链接、对话模型、导出时间、总轮次；
- **分轮次层级**：`## 轮次 N` 下分别区分 `### 👤 用户` 与 `### 🤖 <模型名称>`；
- **图文混排**：正文中直接使用相对路径 `![图片描述](assets/...)` 呈现；
- **生图提示词**：若该轮次触发了图像生成，在回答下方附加 `<details><summary>🔍 查看本轮后台生图详细提示词 (Prompt Details)</summary>...</details>`，方便 Prompt 学习与工作流复用。

## 故障排查与注意事项

1. **分享链接失效或未公开**：
   - 若返回数据为空或 404，需确认分享链接未被作者关闭或删除。
2. **网络超时或协议异常**：
   - 脚本优先使用系统 `curl.exe`。若国内网络直接请求 `gemini.google.com` 超时，请确认网络连接或系统代理环境。
3. **路径脱敏**：
   - 导出的 Markdown 文档一律使用相对路径 `assets/...` 引用资源，不写入任何本机绝对路径。
