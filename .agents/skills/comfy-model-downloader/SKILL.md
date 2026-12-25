---
name: comfy-model-downloader
description: 为本机 ComfyUI 高速下载模型权重（Hugging Face、Civitai、ModelScope 等）、自动识别存放目录、安装模型配套自定义节点及依赖环境。当用户提供模型链接、要求安装或下载 ComfyUI 模型时使用。
---

# ComfyUI 模型高速安装与下载指南

统一规范本机 ComfyUI 模型的下载、目标目录归类、配套节点安装与网络直连/镜像策略，避免环境混淆与多余试错。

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

## 优先直连策略与国内源规范

在开启 TUN 或本地运行代理客户端（如 Clash/Mihomo）的环境中，下载大模型必须遵循以下直连策略，防止系统代理劫持或消耗代理流量：

### 1. 源站优先级（直连首选）
- **第一优先级：ModelScope（魔搭社区，100% 国内纯直连）**：
  - 当模型在魔搭社区存在镜像（如 Qwen 系列、Wan 系列、FLUX、ZhipuAI 等），或用户明确要求**直连不消耗代理流量**时，**首选 ModelScope**。
  - ModelScope 模型全量存储于国内阿里云 OSS，直连速度通常可跑满宽带（10~50+ MB/s），且彻底不涉及海外 302 重定向。
- **第二优先级：Hugging Face 官方国内镜像站（hf-mirror.com）**：
  - 元数据及小文件由大陆镜像直连下发。
  - 二进制大文件（Git-LFS 权重）因成本原因会被 302 重定向到海外 CDN。若开启 TUN 代理，TUN 规则模式通常将海外重定向请求分流至 PROXY。若用户要求强制直连海外源，需提示海外源直连延迟高（握手 >7s）及丢包风险。

### 2. 彻底屏蔽系统代理环境
为避免 Python / `requests` / `urllib` 自动读取 Windows 注册表 WinINet 代理（如 `127.0.0.1:7897`）导致流量回环进代理客户端：
```python
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["NO_PROXY"] = "*"
os.environ["no_proxy"] = "*"
for k in ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"]:
    os.environ.pop(k, None)

# 关键：屏蔽 Windows 注册表代理检测钩子
import urllib.request
urllib.request.getproxies = lambda: {}
```

### 3. pip 依赖安装
- 统一走阿里云或清华镜像直连：
  ```powershell
  $env:no_proxy="*"; $env:NO_PROXY="*"; & 'E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe' -m pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
  ```

## 一键式下载工具使用

内置下载辅助脚本 `scripts/download.py` 已集成上述屏蔽代理、国内镜像与优先直连逻辑：

**从 Hugging Face 镜像直连高速下载**：
```powershell
& 'E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe' .agents/skills/comfy-model-downloader/scripts/download.py --repo "drbaph/HiDream-O1-Image-FP8" --subfolder "diffusion_models/HiDream-O1-Image-fp8"
```

**从 ModelScope 魔搭社区纯直连下载（100% 国内节点，零代理流量）**：
```powershell
& 'E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe' .agents/skills/comfy-model-downloader/scripts/download.py --source modelscope --repo "ZhipuAI/CogVideoX-5b" --subfolder "diffusion_models/CogVideoX-5b"
```
