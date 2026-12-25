#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChatGPT Share Link Reader & Asset Downloader
===========================================
解析 ChatGPT 分享链接（https://chatgpt.com/share/...），提取完整对话、代码块与引用，
并利用本机已登录的 Firefox 浏览器自动获取登录态（AccessToken），静默下载全部高清原图。
"""

import os
import sys
import glob
import json
import re
import shutil
import sqlite3
import argparse
import tempfile
import urllib.request
import urllib.parse
from typing import Dict, List, Optional, Tuple, Any

# 保证控制台与文件编码正常
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:130.0) Gecko/20100101 Firefox/130.0"


def clean_pua_characters(text: str) -> str:
    """清理 OpenAI 内部私有区（PUA）标记字符"""
    return re.sub(r"[\ue000-\uf8ff]", "", text)


def get_firefox_cookie_header() -> str:
    """从本机 Firefox Profile 中提取完整的 chatgpt.com Cookie 标头"""
    if sys.platform == "win32":
        profiles_dir = os.path.expandvars(r"%APPDATA%\Mozilla\Firefox\Profiles")
    elif sys.platform == "darwin":
        profiles_dir = os.path.expanduser("~/Library/Application Support/Firefox/Profiles")
    else:
        profiles_dir = os.path.expanduser("~/.mozilla/firefox")

    if not os.path.exists(profiles_dir):
        return ""

    candidate_dirs = (
        glob.glob(os.path.join(profiles_dir, "*default-release*"))
        or glob.glob(os.path.join(profiles_dir, "*release*"))
        or glob.glob(os.path.join(profiles_dir, "*default*"))
        or glob.glob(os.path.join(profiles_dir, "*"))
    )

    for p_dir in candidate_dirs:
        cookie_db = os.path.join(p_dir, "cookies.sqlite")
        if not os.path.exists(cookie_db):
            continue

        with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tf:
            temp_db = tf.name

        try:
            shutil.copyfile(cookie_db, temp_db)
            conn = sqlite3.connect(temp_db)
            cursor = conn.cursor()
            cursor.execute("SELECT host, name, value FROM moz_cookies WHERE host LIKE '%chatgpt.com%'")
            rows = cursor.fetchall()
            conn.close()

            if rows:
                cookie_parts = [f"{name}={val}" for host, name, val in rows]
                return "; ".join(cookie_parts)
        except Exception:
            pass
        finally:
            if os.path.exists(temp_db):
                try:
                    os.remove(temp_db)
                except Exception:
                    pass

    return ""


def get_chatgpt_access_token(cookie_header: str) -> Optional[str]:
    """通过 Firefox 的 Cookie 请求 /api/auth/session 获取 AccessToken"""
    if not cookie_header:
        return None

    req = urllib.request.Request(
        "https://chatgpt.com/api/auth/session",
        headers={
            "User-Agent": USER_AGENT,
            "Cookie": cookie_header,
            "Referer": "https://chatgpt.com/"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("accessToken")
    except Exception as e:
        sys.stderr.write(f"[Warning] 获取 AccessToken 失败: {e}\n")
        return None


def fetch_share_html(share_url: str) -> str:
    """抓取 ChatGPT 分享页 HTML"""
    req = urllib.request.Request(
        share_url,
        headers={"User-Agent": USER_AGENT}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def parse_share_stream(html: str) -> Tuple[str, List[Any]]:
    """解析 React Router / Remix 流式 enqueue payload"""
    title_match = re.search(r"<title>(.*?)</title>", html)
    raw_title = title_match.group(1).replace("ChatGPT - ", "").strip() if title_match else "ChatGPT 分享对话"

    pattern = r"streamController\.enqueue\((\"(?:\\.|[^\"\\])*\")\);"
    matches = re.findall(pattern, html)
    if not matches:
        raise ValueError("无法在 HTML 中定位 streamController.enqueue 数据块")

    decoded_json = json.loads(matches[0])
    payload = json.loads(decoded_json)
    return raw_title, payload


def extract_conversation_and_images(payload: List[Any], share_id: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """从扁平序列化 payload 中提取对话消息和图片资产元数据"""
    images_meta = []
    seen_file_ids = set()

    for idx, item in enumerate(payload):
        if isinstance(item, dict) and "_305" in item and "_900" in item:
            val_305 = payload[item["_305"]] if isinstance(item["_305"], int) and item["_305"] < len(payload) else item["_305"]
            if val_305 == "image_asset_pointer":
                asset_ptr = payload[item["_900"]] if isinstance(item["_900"], int) and item["_900"] < len(payload) else item["_900"]
                if isinstance(asset_ptr, str) and "file_" in asset_ptr:
                    m = re.search(r"(file_[0-9a-zA-Z_]+)", asset_ptr)
                    file_id = m.group(1) if m else None
                    if file_id and file_id not in seen_file_ids:
                        seen_file_ids.add(file_id)
                        width = payload[item.get("_43", 0)] if isinstance(item.get("_43"), int) else 0
                        height = payload[item.get("_45", 0)] if isinstance(item.get("_45"), int) else 0
                        size_bytes = payload[item.get("_902", 0)] if isinstance(item.get("_902"), int) else 0
                        images_meta.append({
                            "file_id": file_id,
                            "asset_pointer": asset_ptr,
                            "width": width,
                            "height": height,
                            "size_bytes": size_bytes
                        })

    # 提取对话文本块
    turns = []
    seen_texts = set()
    for item in payload:
        if isinstance(item, str) and len(item.strip()) > 15:
            if item.startswith("http") or "route" in item or item.startswith("assets/") or item.startswith("P3401"):
                continue
            cleaned = clean_pua_characters(item).strip()
            if cleaned and cleaned not in seen_texts and len(cleaned) > 20:
                if any(k in cleaned for k in ["你", "我", "问题", "建议", "执行", "修复", "电脑", "```", "###", "##"]):
                    seen_texts.add(cleaned)
                    turns.append(cleaned)

    return turns, images_meta


def download_image_file(file_id: str, share_id: str, access_token: str, save_path: str) -> bool:
    """使用 AccessToken 解析并下载原图"""
    api_url = f"https://chatgpt.com/backend-api/files/download/{file_id}?shared_conversation_id={share_id}"
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": USER_AGENT,
            "Authorization": f"Bearer {access_token}",
            "Referer": f"https://chatgpt.com/share/{share_id}"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            download_url = data.get("download_url")
            if not download_url:
                return False

            img_req = urllib.request.Request(download_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(img_req, timeout=20) as img_resp:
                with open(save_path, "wb") as f:
                    f.write(img_resp.read())
            return True
    except Exception as e:
        sys.stderr.write(f"[Error] 下载图片 {file_id} 失败: {e}\n")
        return False


def main():
    parser = argparse.ArgumentParser(description="ChatGPT 分享链接解析与原图下载工具 (通过 Firefox 登录态)")
    parser.add_argument("url", help="ChatGPT 分享 URL，例如 https://chatgpt.com/share/xxxx")
    parser.add_argument("--output-dir", "-o", default="chat_export", help="导出保存目录 (默认: chat_export)")
    parser.add_argument("--no-images", action="store_true", help="不下载原图附件")
    args = parser.parse_args()

    share_match = re.search(r"share/([0-9a-fA-F-]+)", args.url)
    if not share_match:
        sys.stderr.write("错误: 无效的 ChatGPT share 链接\n")
        sys.exit(1)
    share_id = share_match.group(1)

    os.makedirs(args.output_dir, exist_ok=True)
    images_dir = os.path.join(args.output_dir, "images")

    print(f"[*] 正在抓取分享链接: {args.url}")
    html = fetch_share_html(args.url)
    title, payload = parse_share_stream(html)
    print(f"[+] 会话标题: {title}")

    turns, images_meta = extract_conversation_and_images(payload, share_id)
    print(f"[+] 提取到文本段落: {len(turns)} 项, 发现关联图片: {len(images_meta)} 张")

    # 处理图片下载（通过 Firefox 登录态）
    downloaded_images = []
    if images_meta and not args.no_images:
        print("[*] 正在从 Firefox 浏览器自动提取 ChatGPT 登录态...")
        cookie_header = get_firefox_cookie_header()
        if cookie_header:
            token = get_chatgpt_access_token(cookie_header)
            if token:
                print(f"[+] 成功从 Firefox 获取 AccessToken (长度: {len(token)})，开始静默下载原图...")
                os.makedirs(images_dir, exist_ok=True)
                for idx, img in enumerate(images_meta, 1):
                    file_id = img["file_id"]
                    img_name = f"image_{idx}_{file_id[:16]}.jpg"
                    img_path = os.path.join(images_dir, img_name)
                    success = download_image_file(file_id, share_id, token, img_path)
                    if success:
                        print(f"    - [{idx}/{len(images_meta)}] 已下载: {img_name}")
                        downloaded_images.append(os.path.relpath(img_path, args.output_dir))
                    else:
                        print(f"    - [{idx}/{len(images_meta)}] 下载失败: {file_id}")
            else:
                print("[-] 未能通过 Firefox Cookie 换取 AccessToken，跳过原图下载。")
        else:
            print("[-] 未检测到 Firefox 中的 chatgpt.com 登录 Cookie，跳过原图下载。")

    # 生成 Markdown 交付文档
    md_path = os.path.join(args.output_dir, "conversation.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write(f"> **原始链接**: {args.url}  \n")
        f.write(f"> **导出时间**: {sys.platform} 本地导出  \n\n")

        if downloaded_images:
            f.write("## 附件图片\n\n")
            for img_rel in downloaded_images:
                f.write(f"![附件图片]({img_rel.replace(os.sep, '/')})\n\n")

        f.write("## 对话正文\n\n")
        for idx, turn in enumerate(turns, 1):
            f.write(f"{turn}\n\n---\n\n")

    print(f"[√] 导出完成！已保存至: {md_path}")


if __name__ == "__main__":
    main()
