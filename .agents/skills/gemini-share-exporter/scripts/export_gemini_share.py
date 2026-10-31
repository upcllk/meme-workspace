#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gemini Share Exporter
Exports shared conversations from share.gemini.google links into clean Markdown and downloads all referenced images to local assets.
"""

import os
import sys
import re
import json
import argparse
import subprocess
import urllib.request
import urllib.parse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8')

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

def clean_filename(name: str) -> str:
    """Sanitize string for directory and file names."""
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    name = re.sub(r'\s+', " ", name).strip()
    return name[:60] if name else "gemini_share"

def extract_share_id(url_or_id: str) -> str:
    """Extract the share ID from a Gemini share link or raw ID."""
    url_or_id = url_or_id.strip()
    if re.match(r'^[a-zA-Z0-9_-]{10,20}$', url_or_id):
        return url_or_id

    # If it already contains /share/<id>
    m = re.search(r'/share/([a-zA-Z0-9_-]+)', url_or_id)
    if m:
        return m.group(1)

    # Follow redirects via urllib
    try:
        req = urllib.request.Request(url_or_id, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=15) as resp:
            final_url = resp.geturl()
            m = re.search(r'/share/([a-zA-Z0-9_-]+)', final_url)
            if m:
                return m.group(1)
    except Exception:
        pass

    # Fallback to curl to resolve redirection
    try:
        cmd = ["curl.exe", "-sIL", "-A", USER_AGENT, url_or_id]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        matches = re.findall(r'[Ll]ocation:\s*(https?://[^\r\n]+)', res.stdout)
        for loc in reversed(matches):
            m = re.search(r'/share/([a-zA-Z0-9_-]+)', loc)
            if m:
                return m.group(1)
    except Exception:
        pass

    raise ValueError(f"无法从输入提取有效的 Gemini 分享 ID: {url_or_id}")

def fetch_conversation_data(share_id: str) -> dict:
    """Fetch shared conversation via Google batchexecute RPC (ujx1Bf)."""
    rpc_id = "ujx1Bf"
    payload_inner = json.dumps([None, share_id])
    f_req = json.dumps([[[rpc_id, payload_inner, None, "generic"]]])
    data = urllib.parse.urlencode({"f.req": f_req})
    url = f"https://gemini.google.com/_/BardChatUi/data/batchexecute?rpcids={rpc_id}&source-path=%2Fshare%2F{share_id}&bl=boq_gemini-web-uiserver_20261029.22_p0&hl=zh-CN&_reqid=12345&rt=c"

    # 1. 优先使用 curl.exe 处理 TLS / HTTP2
    try:
        cmd = [
            "curl.exe",
            "-sL",
            "-X", "POST",
            "-H", "Content-Type: application/x-www-form-urlencoded;charset=UTF-8",
            "-H", f"User-Agent: {USER_AGENT}",
            "--data", data,
            url
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=30)
        if res.returncode == 0 and len(res.stdout) > 500:
            for line in res.stdout.splitlines():
                if line.startswith('[["wrb.fr"'):
                    outer = json.loads(line)
                    if outer[0][2]:
                        return json.loads(outer[0][2])
    except Exception as e:
        print(f"[提示] curl 请求异常 ({e})，尝试切换至 urllib...", file=sys.stderr, flush=True)

    # 2. 回退使用 urllib
    req = urllib.request.Request(
        url,
        data=data.encode("utf-8"),
        headers={
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            "User-Agent": USER_AGENT,
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")
        for line in raw.splitlines():
            if line.startswith('[["wrb.fr"'):
                outer = json.loads(line)
                if outer[0][2]:
                    return json.loads(outer[0][2])

    raise ValueError(f"未能获取到分享 ID {share_id} 的有效对话数据")

def extract_image_mappings(obj) -> dict:
    """递归提取模型元数据中的占位符与真实图片 URL 的映射关系。"""
    mapping = {}
    if isinstance(obj, list):
        placeholder = None
        for item in obj:
            if isinstance(item, list) and len(item) == 1 and isinstance(item[0], str) and item[0].startswith("http://googleusercontent.com/"):
                placeholder = item[0]
                break

        if placeholder:
            s = json.dumps(obj, ensure_ascii=False)
            urls = re.findall(r'https?://[^\s"\'\\,\]]+', s)
            valid_urls = [
                u for u in urls
                if any(k in u for k in ["lh3.googleusercontent.com", "preview.redd.it", "encrypted-tbn0", "i.imgur.com", "i.redd.it"])
            ]
            if valid_urls:
                mapping[placeholder] = valid_urls[0]

        for item in obj:
            mapping.update(extract_image_mappings(item))
    elif isinstance(obj, dict):
        for val in obj.values():
            mapping.update(extract_image_mappings(val))
    return mapping

def extract_imagen_prompts(c0) -> list:
    """从候选节点中提取真实的 Imagen 生图英文提示词。"""
    prompts = []
    def search_recursive(obj):
        if isinstance(obj, list):
            s = json.dumps(obj, ensure_ascii=False)
            if "imagen" in s:
                for elem in obj:
                    if isinstance(elem, str) and len(elem) > 40 and not elem.startswith("http") and not elem.startswith("CmoK") and not elem.startswith("watermarked"):
                        if any(w in elem.lower() for w in ["photo", "shot", "cinematic", "lighting", "character", "style", "view", "grain", "yellow", "render"]):
                            if elem not in prompts:
                                prompts.append(elem)
                    search_recursive(elem)
        elif isinstance(obj, dict):
            for v in obj.values():
                search_recursive(v)
    if c0 and len(c0) > 12:
        search_recursive(c0[12])
    return prompts

def download_image(url: str, dest_path: str) -> bool:
    """下载单张图片并保存到目标位置。"""
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
        return True

    # 优先 curl 下载
    try:
        cmd = ["curl.exe", "-sL", "-A", USER_AGENT, "-o", dest_path, url]
        res = subprocess.run(cmd, timeout=30)
        if res.returncode == 0 and os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
            return True
    except Exception:
        pass

    # 回退 urllib 下载
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=30) as resp:
            with open(dest_path, "wb") as f:
                f.write(resp.read())
        return os.path.exists(dest_path) and os.path.getsize(dest_path) > 0
    except Exception as e:
        print(f"[警告] 图片下载失败 ({url}): {e}", file=sys.stderr, flush=True)
        return False

def export_conversation(share_url: str, output_dir: str = None, markdown_file: str = None, assets_dir_name: str = "assets", max_workers: int = 5) -> tuple:
    """主导出函数：解析分享链接、下载素材至 assets 并生成 Markdown 文件。"""
    print(f"[*] 解析分享链接: {share_url}", flush=True)
    share_id = extract_share_id(share_url)
    print(f"[*] 分享 ID: {share_id}", flush=True)

    data = fetch_conversation_data(share_id)
    turns = data[0][1]

    # 提取会话标题与模型信息
    title = "Gemini Conversation"
    model_name = "Gemini"
    try:
        if len(data[0]) > 2 and data[0][2] and isinstance(data[0][2], list):
            if len(data[0][2]) > 1 and data[0][2][1]:
                title = data[0][2][1]
            if len(data[0][2]) > 7 and data[0][2][7] and len(data[0][2][7]) > 2 and data[0][2][7][2]:
                model_name = data[0][2][7][2]
    except Exception:
        pass

    if title == "Gemini Conversation" and turns:
        u0 = turns[0][2][0][0] if turns[0][2] and turns[0][2][0] else ""
        if u0:
            title = clean_filename(u0.split("\n")[0])[:30]

    safe_title = clean_filename(title)
    if not output_dir:
        output_dir = os.path.join(".", safe_title)
    output_dir = os.path.abspath(output_dir)
    assets_dir = os.path.join(output_dir, assets_dir_name)
    os.makedirs(assets_dir, exist_ok=True)

    if not markdown_file:
        markdown_file = os.path.join(output_dir, f"{safe_title}.md")
    else:
        markdown_file = os.path.abspath(markdown_file)

    print(f"[*] 对话标题: {title}", flush=True)
    print(f"[*] 对话模型: {model_name}", flush=True)
    print(f"[*] 对话轮次: {len(turns)} 轮", flush=True)
    print(f"[*] 输出目录: {output_dir}", flush=True)
    print(f"[*] 资源目录: {assets_dir}", flush=True)

    download_tasks = []

    md_lines = []
    md_lines.append(f"# {title}\n")
    md_lines.append(f"> **来源链接**: [https://gemini.google.com/share/{share_id}](https://gemini.google.com/share/{share_id})  ")
    md_lines.append(f"> **对话模型**: `{model_name}`  ")
    md_lines.append(f"> **导出时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    md_lines.append(f"> **对话轮次**: {len(turns)} 轮\n")
    md_lines.append("---\n")

    for t_idx, turn in enumerate(turns):
        turn_num = t_idx + 1
        md_lines.append(f"## 轮次 {turn_num}\n")

        # 1. 用户输入解析
        user_part = turn[2]
        user_text = user_part[0][0] if user_part and len(user_part) > 0 and len(user_part[0]) > 0 else ""
        md_lines.append(f"### 👤 用户\n\n{user_text}\n")

        # 用户附图解析
        user_s = json.dumps(user_part, ensure_ascii=False)
        user_imgs = list(dict.fromkeys(re.findall(r'https://lh3\.googleusercontent\.com/[^\s"\'\\,\]]+', user_s)))
        if user_imgs:
            md_lines.append("\n**用户附图：**\n")
            for u_idx, u_url in enumerate(user_imgs):
                fname = f"turn_{turn_num:02d}_user_{u_idx+1:02d}.jpg"
                fpath = os.path.join(assets_dir, fname)
                download_tasks.append((u_url, fpath))
                md_lines.append(f"![用户附图 {u_idx+1}]({assets_dir_name}/{fname})\n")

        # 2. 模型回复解析
        model_part = turn[3]
        model_text = ""
        c0 = None
        if model_part and len(model_part) > 0 and model_part[0]:
            c0 = model_part[0][0]
            if len(c0) > 1 and c0[1]:
                if isinstance(c0[1], list):
                    model_text = "".join(str(item) for item in c0[1])
                else:
                    model_text = str(c0[1])

        # 提取模型元数据映射
        mapping = {}
        if c0 and len(c0) > 12 and c0[12]:
            mapping = extract_image_mappings(c0[12])

        # 替换正文中的占位符
        model_img_counter = 1
        for placeholder, real_url in mapping.items():
            if placeholder in model_text:
                fname = f"turn_{turn_num:02d}_model_{model_img_counter:02d}.jpg"
                fpath = os.path.join(assets_dir, fname)
                download_tasks.append((real_url, fpath))
                model_text = model_text.replace(placeholder, f"![模型插图 {model_img_counter}]({assets_dir_name}/{fname})")
                model_img_counter += 1

        # 若正文中未包含占位符但存在生成图（例如整段只输出图片占位符）
        if not model_text.strip() and mapping:
            for placeholder, real_url in mapping.items():
                fname = f"turn_{turn_num:02d}_model_{model_img_counter:02d}.jpg"
                fpath = os.path.join(assets_dir, fname)
                download_tasks.append((real_url, fpath))
                model_text += f"\n![生成图片]({assets_dir_name}/{fname})\n"
                model_img_counter += 1

        md_lines.append(f"\n### 🤖 {model_name}\n\n{model_text.strip()}\n")

        # 3. 提取底层 Imagen 生图提示词
        gen_prompts = extract_imagen_prompts(c0)
        if gen_prompts:
            md_lines.append("\n<details><summary>🔍 查看本轮后台生图详细提示词 (Prompt Details)</summary>\n")
            for gp in gen_prompts:
                md_lines.append(f"> ```text\n> {gp}\n> ```\n")
            md_lines.append("</details>\n")

        md_lines.append("\n---\n")

    # 并发下载所有图片至 assets
    print(f"[*] 正在下载 {len(download_tasks)} 张图片至 {assets_dir_name}/ ...", flush=True)
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(download_image, url, path) for url, path in download_tasks]
        success_count = sum(1 for f in futures if f.result())
    print(f"[*] 图片下载完成: 成功 {success_count}/{len(download_tasks)} 张", flush=True)

    # 写入 Markdown 文件
    with open(markdown_file, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print(f"[+] Markdown 文档导出成功: {markdown_file}", flush=True)

    return markdown_file, assets_dir

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export Gemini share link to Markdown with assets.")
    parser.add_argument("url", help="Gemini share link or share ID (e.g. https://share.gemini.google/xxxx)")
    parser.add_argument("-o", "--output-dir", help="Output directory path (defaults to sanitized conversation title)")
    parser.add_argument("-f", "--file", help="Specific output markdown file path")
    parser.add_argument("-a", "--assets-name", default="assets", help="Name of assets folder (default: assets)")
    parser.add_argument("-w", "--workers", type=int, default=5, help="Concurrent image download workers (default: 5)")
    args = parser.parse_args()

    export_conversation(args.url, args.output_dir, args.file, args.assets_name, args.workers)
