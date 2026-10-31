import argparse
import os
import sys
from pathlib import Path

DEFAULT_COMFY_MODELS = Path(r"E:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\models")

def setup_mirror_env():
    os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    os.environ["NO_PROXY"] = "*"
    for key in ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"]:
        os.environ.pop(key, None)

def main():
    parser = argparse.ArgumentParser(description="ComfyUI Model Downloader using HF Mirror")
    parser.add_argument("--repo", required=True, help="Hugging Face repo ID (e.g. drbaph/HiDream-O1-Image-FP8)")
    parser.add_argument("--subfolder", required=True, help="Target subfolder under models (e.g. diffusion_models/HiDream-O1-Image-fp8)")
    parser.add_argument("--file", help="Specific file to download instead of entire repo snapshot")
    parser.add_argument("--ignore", nargs="*", default=["assets/*", "*.png", "*.webp"], help="Patterns to ignore during snapshot download")
    args = parser.parse_args()

    setup_mirror_env()

    target_dir = DEFAULT_COMFY_MODELS / args.subfolder
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"[comfy-model-downloader] Mirror: {os.environ.get('HF_ENDPOINT')}")
    print(f"[comfy-model-downloader] Target: {target_dir}")

    try:
        from huggingface_hub import hf_hub_download, snapshot_download
    except ImportError:
        print("[comfy-model-downloader] Error: huggingface_hub is not installed in the current Python environment.")
        sys.exit(1)

    if args.file:
        print(f"[comfy-model-downloader] Downloading single file '{args.file}' from '{args.repo}'...")
        path = hf_hub_download(
            repo_id=args.repo,
            filename=args.file,
            local_dir=str(target_dir),
            local_dir_use_symlinks=False,
        )
        print(f"[comfy-model-downloader] Downloaded: {path}")
    else:
        print(f"[comfy-model-downloader] Downloading snapshot from '{args.repo}'...")
        path = snapshot_download(
            repo_id=args.repo,
            local_dir=str(target_dir),
            local_dir_use_symlinks=False,
            ignore_patterns=args.ignore,
        )
        print(f"[comfy-model-downloader] Snapshot download complete: {path}")

if __name__ == "__main__":
    main()
