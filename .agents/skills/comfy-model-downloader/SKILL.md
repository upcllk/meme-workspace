---
name: comfy-model-downloader
description: 为本机 ComfyUI 高速下载模型权重（Hugging Face、Civitai、ModelScope 等）、自动识别存放目录、安装模型配套自定义节点及依赖环境。当用户提供模型链接、要求安装或下载 ComfyUI 模型时使用。
---

# ComfyUI 模型高速安装与下载指南

统一规范本机 ComfyUI 模型的下载、目标目录归类、配套节点安装与网络镜像策略，避免环境混淆与多余试错。

## 本机 ComfyUI 环境规范

本机采用 ComfyUI Desktop 架构，存在多个分工不同的目录结构，必须严格区分：

### 1. 目录职责分工
- **`E:\AI\ComfyUI`（客户端本体与外部扩展存储）**：
  - `Desktop/`：Comfy Desktop 的 Electron 前端程序本体（`Comfy Desktop.exe` 及客户端运行时）。
  - `install/`：客户端初次安装及更新包备份。
  - `models/`：作为外部附加模型存储，通过 `extra_model_paths.yaml` 挂载到 ComfyUI（如 MiniMax-H3 系列 GGUF 模型）。
- **`E:\Comfy-Desktop`（运行时核心与数据目录）**：
  - `ComfyUI-Installs/ComfyUI/ComfyUI/`：**核心主仓库**，包含真正的 ComfyUI 源码、`custom_nodes/`、内置 `models/`。
  - `ComfyUI-Shared/`：跨版本共享的数据（`input`、`output`、`models`）。
  - `ComfyUI-Cache/`：前端与下载缓存。

### 2. Python 解释器唯一标准
- **运行 Python 脚本、安装 pip 依赖、执行下载器时，唯一合法解释器**：
  `E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe`
  （已预装 PyTorch 2.x + CUDA 13、transformers、accelerate、diffusers 等全量依赖）。
- **严禁使用**：
  `E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\standalone-env\python.exe`
  （此环境为仅含 uv 的轻量引导器，无 PyTorch，调用会报 `ModuleNotFoundError: No module named 'torch'`）。

## 模型类型与目标目录映射

下载模型前，先确定其架构与格式，存放至 `E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\models/` 下对应子目录：

| 模型类型 / 架构 | 典型代表 | 目标子目录 |
| :--- | :--- | :--- |
| **Diffusion / DiT 核心模型** | HiDream-O1, Flux, Qwen-Image, Wan, SD3.5 | `models/diffusion_models/<model_folder>/` 或单文件 |
| **标准 Checkpoint 全量模型** | SD 1.5, SDXL, Pony, Illustrious 单文件 | `models/checkpoints/` |
| **LoRA 权重** | 角色、风格、动作微调权重 | `models/loras/` |
| **文本编码器 (Text Encoder)** | CLIP, T5-XXL, Qwen2.5-VL, Gemma | `models/text_encoders/` 或 `models/clip/` |
| **VAE 权重** | 独立 VAE 解码器 | `models/vae/` |
| **ControlNet / 适配器** | ControlNet, IP-Adapter, T2I-Adapter | `models/controlnet/` 或 `models/clip_vision/` |

## 网络与国内镜像下载策略

本机开启 TUN 时，底层 DNS 可能解析为虚拟 Fake-IP。下载模型必须使用国内镜像直连，绕过代理：

1. **Hugging Face 模型镜像**：
   - 官方国内镜像源：`https://hf-mirror.com`
   - 下载命令必须显式清除代理变量并设置全局无代理：
     ```python
     os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
     os.environ['NO_PROXY'] = '*'
     for k in ['HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'http_proxy', 'https_proxy', 'all_proxy']:
         os.environ.pop(k, None)
     ```
2. **Python 依赖源**：
   - 统一走阿里云或清华镜像：`-i https://mirrors.aliyun.com/pypi/simple/`。
3. **`hf-xet` 传输缓冲认知**：
   - Hugging Face 新传输协议在内存充裕时会自动将分块数据暂存 RAM 缓冲区（最高数 GB），磁盘临时文件大小短期未刷新为正常现象，可通过进程内存或网络吞吐确认。

## 关键避坑：镜像站大文件重定向与 TUN 代理分流

### 1. 现象与底层原理
- **小文件（配置/分词器）**：由 `hf-mirror.com` 大陆镜像直接下发，Clash 规则模式匹配国内规则走 `DIRECT`（直连），不消耗代理流量。
- **大文件（Git-LFS 权重，如 safetensors/bin）**：国内镜像站因存储成本极高，不会在本地缓存所有海量（数十 PB）二进制模型，而是返回 `HTTP 302` 重定向至底层海外源站（如 `*.hf.co`、`cas-bridge.xethub.hf.co`、`us.aws.cdn.hf.co`）。
- **TUN 模式下的分流结果**：Clash 的规则模式在捕获到这些 `*.hf.co` 海外请求时，会根据规则将其分流给**代理节点（PROXY）**，从而消耗购买的 TUN 代理流量。

### 2. 若强制直连海外源站会怎样？（实测证据）
- **直连测试数据**：
  - TCP 建连延迟高，TLS 握手耗时高达 **7.9 秒**（相比走代理节点的 100ms 慢了近 80 倍）。
  - 大陆物理网卡直连 AWS CloudFront/US 节点极易出现超时、丢包、限速（常降至几十 KB/s）甚至 HTTP 403/重置。
- **推荐策略**：
  - **默认推荐**：允许通过 TUN 代理拉取重定向后的海外权重文件，速度最快、稳定性最高（通常稳定在 4~10 MB/s）。
  - **若用户严格要求不消耗代理流量**：优先检查并改用 **ModelScope（魔搭社区）** 的官方/社区镜像；若必须直连海外源，提前提示用户直连的高延迟与失败率。

## 配套自定义节点安装流程

若模型依赖专用的 ComfyUI 自定义节点（如 `HiDream_O1-ComfyUI`）：
1. 进入自定义节点目录：`E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\custom_nodes\`
2. 克隆节点仓库：`git clone <git_repo_url>`
3. 使用 ComfyUI 真正 `.venv` 的 Python 安装依赖：
   ```powershell
   & 'E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe' -m pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
   ```

## 一键式下载工具使用

本技能提供内置下载辅助脚本 `scripts/download.py`，支持自动配置镜像、屏蔽代理、断点续传及多线程拉取：

```powershell
& 'E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe' .agents/skills/comfy-model-downloader/scripts/download.py --repo "drbaph/HiDream-O1-Image-FP8" --subfolder "diffusion_models/HiDream-O1-Image-fp8"
```
