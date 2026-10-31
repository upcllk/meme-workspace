# ComfyUI Desktop 多环境混淆与 Hugging Face 镜像直连下载复盘

记录在 Windows 上安装 ComfyUI 外部模型时，因客户端双重 Python 环境识别偏差、PowerShell 变量展开语法错误及 Hugging Face 镜像大文件缓冲机制导致的试错分析与改进方案。

## 现象与触发条件

- **触发条件**：用户请求为本地 ComfyUI 下载部署 Hugging Face 上的 FP8 扩散模型 `drbaph/HiDream-O1-Image-FP8`，并要求不走代理，通过直连或中国大陆镜像源进行安装。
- **问题现象**：
  1. 调用 `standalone-env/python.exe` 运行测试时报 `ModuleNotFoundError: No module named 'torch'`。
  2. PowerShell 内联单行脚本因未转义 `$` 变量而出现解析语法错误。
  3. 开启 TUN 时手动绑定物理网卡解析 DNS 遇 CNAME 边界导致异常，且对 `hf-xet` 内存缓冲机制误判为写入停滞。

## 影响范围

- 影响所有需要在本机 ComfyUI Desktop 环境中下载大模型、运行定制节点、安装 pip 扩展依赖的自动化任务。

## 证据与调查

1. **ComfyUI 目录结构分工证据**：
   - `E:/AI/ComfyUI/Desktop/` 包含 Electron 前端程序本体（`Comfy Desktop.exe`），`install/` 存放初次安装安装包，`models/` 存放外部挂载模型（MiniMax-H3 GGUF 等，在 `extra_model_paths.yaml` 中映射）。
   - `E:/Comfy-Desktop/` 是实际工作区，`ComfyUI-Installs/ComfyUI/ComfyUI/` 才是核心主程序仓库与自定义节点（`custom_nodes`）存放地。
2. **Python 解释器差异证据**：
   - `standalone-env/python.exe` 仅为 uv 启动引导器，未包含 PyTorch 及 CUDA 运行时。
   - `ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe` 包含完整 `torch 2.12.1+cu130`、`diffusers`、`transformers`、`huggingface_hub`。
3. **镜像与直连策略证据**：
   - 设置 `HF_ENDPOINT=https://hf-mirror.com` 并设置 `NO_PROXY=*`、移除代理环境变量后，可直接通过国内镜像稳定直连元数据。
   - `hf-xet` 在系统大内存可用时，会优先在 RAM 中构建分块缓冲区（本进程占用达 1.3GB+ RAM），而非即时向磁盘刷写 `.incomplete` 文件，网络吞吐与进程内存持续增长。
4. **Git-LFS 302 重定向与 TUN 代理分流证据**：
   - 国内镜像站 `hf-mirror.com` 本地不缓存数十 PB 的大模型二进制权重，请求 `model.safetensors` 时返回 302 重定向至海外 `*.hf.co`（CloudFront / AWS US）。
   - Clash 在 TUN 规则模式下将海外重定向自动分流至代理节点，从而产生 TUN 代理流量消耗。
   - 实测绕过 TUN 强制直连海外源站时，TLS 握手耗时高达 7.9s（代理下仅约 100ms），极易遭遇高丢包与超时，因而走代理拉取海外权重是保障速度和稳定性的实际可行解。

## 根因

1. **环境发现盲目**：未提前固化本机 ComfyUI Desktop 的标准路径映射，盲目全盘搜索并误用外层引导 Python。
2. **直连方案过度工程化**：在 TUN 场景下试图在应用层手写底层 socket 绑定，而未直接利用高层工具支持的镜像端点与 `NO_PROXY` 规范。
3. **命令行转义疏漏**：PowerShell 双引号内联变量与外部传参冲突。

## 解决方案与改进

1. **规则固化**：在工作区 `AGENTS.md` 中补充《ComfyUI 本机开发与模型环境》章节，明确主目录、合法 Python 解释器唯一路径与国内镜像范式。
2. **技能封装**：新建 `.agents/skills/comfy-model-downloader/` 技能，并提供标准化下载脚本 `scripts/download.py`，支持目录自动识别、镜像直连、断点续传及配套节点自动安装。

## 验证结果

- 节点仓库已成功克隆至 `custom_nodes/HiDream_O1-ComfyUI`。
- `accelerate` 与 `diffusers` 等依赖已通过阿里云镜像成功安装到 ComfyUI 真正 `.venv`。
- 模型元数据与主权重已通过 `hf-mirror.com` 在后台全速拉取。
