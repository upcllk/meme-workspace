import argparse
import os
import sys
from pathlib import Path

DEFAULT_COMFY_MODELS = Path(r"E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\models")

def setup_direct_env():
    """强制环境直连，绕过所有显式代理环境变量以及 Windows WinINet 系统代理"""
    os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    os.environ["NO_PROXY"] = "*"
    os.environ["no_proxy"] = "*"
    for key in ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"]:
        os.environ.pop(key, None)

    # 拦截 Python urllib 对 Windows 注册表 WinINet 代理（如 127.0.0.1:7897）的自动读取
    try:
        import urllib.request
        urllib.request.getproxies = lambda: {}
    except Exception:
        pass

def download_huggingface(repo_id: str, target_dir: Path, file_name: str | None = None, ignore_patterns: list[str] | None = None):
    try:
        from huggingface_hub import hf_hub_download, snapshot_download
    except ImportError:
        print("[comfy-model-downloader] 错误: 当前 Python 环境未安装 huggingface_hub。")
        sys.exit(1)

    print(f"[comfy-model-downloader] [HF-Mirror 直连模式] 镜像端点: {os.environ.get('HF_ENDPOINT')}")
    print(f"[comfy-model-downloader] 目标路径: {target_dir}")

    if file_name:
        print(f"[comfy-model-downloader] 开始下载单文件 '{file_name}' (Repo: '{repo_id}')...")
        path = hf_hub_download(
            repo_id=repo_id,
            filename=file_name,
            local_dir=str(target_dir),
            local_dir_use_symlinks=False,
        )
        print(f"[comfy-model-downloader] 单文件下载完成: {path}")
    else:
        print(f"[comfy-model-downloader] 开始下载 Snapshot (Repo: '{repo_id}')...")
        path = snapshot_download(
            repo_id=repo_id,
            local_dir=str(target_dir),
            local_dir_use_symlinks=False,
            ignore_patterns=ignore_patterns or ["assets/*", "*.png", "*.webp"],
        )
        print(f"[comfy-model-downloader] Snapshot 完整下载完成: {path}")

def download_modelscope(repo_id: str, target_dir: Path, file_name: str | None = None):
    try:
        from modelscope.hub.snapshot_download import snapshot_download as ms_snapshot_download
        from modelscope.hub.file_download import model_file_download as ms_file_download
    except ImportError:
        print("[comfy-model-downloader] 提示: 当前环境未安装 modelscope SDK。")
        print("请在 ComfyUI 虚拟环境运行以下命令安装魔搭社区 SDK（使用阿里云镜像直连）：")
        print("  & 'E:\\Comfy-Desktop\\ComfyUI-Installs\\ComfyUI\\ComfyUI\\.venv\\Scripts\\python.exe' -m pip install modelscope -i https://mirrors.aliyun.com/pypi/simple/")
        sys.exit(1)

    print(f"[comfy-model-downloader] [ModelScope 国内纯直连模式] 目标路径: {target_dir}")

    if file_name:
        print(f"[comfy-model-downloader] 开始从 ModelScope 下载单文件 '{file_name}' (Repo: '{repo_id}')...")
        path = ms_file_download(
            model_id=repo_id,
            file_path=file_name,
            local_dir=str(target_dir),
        )
        print(f"[comfy-model-downloader] ModelScope 单文件下载完成: {path}")
    else:
        print(f"[comfy-model-downloader] 开始从 ModelScope 下载完整模型 (Repo: '{repo_id}')...")
        path = ms_snapshot_download(
            model_id=repo_id,
            local_dir=str(target_dir),
        )
        print(f"[comfy-model-downloader] ModelScope 模型下载完成: {path}")

def main():
    parser = argparse.ArgumentParser(description="ComfyUI Model Downloader (优先直连与高速国内镜像)")
    parser.add_argument("--repo", required=True, help="模型仓库 ID (如 drbaph/HiDream-O1-Image-FP8 或 ZhipuAI/CogVideoX-5b)")
    parser.add_argument("--subfolder", required=True, help="存放于 models 下的相对子目录 (如 diffusion_models/HiDream-O1-Image-fp8)")
    parser.add_argument("--source", choices=["hf", "modelscope"], default="hf", help="下载源: 'hf' 为 HuggingFace 国内镜像，'modelscope' 为魔搭社区纯直连 (默认: hf)")
    parser.add_argument("--file", help="指定下载单个权重文件 (可选)")
    parser.add_argument("--ignore", nargs="*", default=["assets/*", "*.png", "*.webp"], help="快照下载时忽略的文件匹配规则 (默认排除图片与预览资源)")
    args = parser.parse_args()

    setup_direct_env()

    target_dir = DEFAULT_COMFY_MODELS / args.subfolder
    target_dir.mkdir(parents=True, exist_ok=True)

    if args.source == "modelscope":
        download_modelscope(repo_id=args.repo, target_dir=target_dir, file_name=args.file)
    else:
        download_huggingface(repo_id=args.repo, target_dir=target_dir, file_name=args.file, ignore_patterns=args.ignore)

if __name__ == "__main__":
    main()
