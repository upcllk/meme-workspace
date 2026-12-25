"""整理 EP01 素材并导出对白。用 python pack_episode.py <新目录>，需要 FFmpeg。"""
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
from array import array
from html import escape
from pathlib import Path

EP = Path(__file__).resolve().parent
PROJECT = EP.parents[1]
RATE = 44100
FULL = "00 EP01 这车不能坐（冬日省电版）整集对白.mp3"
DOC = "01 剧本与字幕"
SHOTS = "02 分段配音"
LINES = "03 逐句干声"
ART = "04 角色与场景"
FRAMES = "05 关键帧"
FILM = "06 视频"
SOURCE = "07 原始工程与备选"
TITLES = ["摔门报尾号", "暖风要加钱", "免费香薰", "抄巷子省五块", "黄金脚法", "五星才放行", "摔门跑路"]
ACTION = [
    "大肥鱼上车摔门。司机心疼车门，接着报错尾号，乘客冷脸纠正。",
    "大肥鱼伸手试风，听到加钱才按计算器。她瞥见司机腿上的粉色暖手宝。",
    "绿烟飘来。乘客捂鼻按降窗键，车窗纹丝不动。",
    "司机拐进雪巷，乘客指着导航质问，车身一路颠簸。",
    "先演两轮前窜和急刹。铁盆晃动，大肥鱼捂胃喊停。",
    "提前停车。大肥鱼按键拉门，门没有开。司机逼问后静默一秒，乘客认怂。",
    "解锁下车。乘客松手后整扇门掉进雪地，她往远处跑，司机愣在空门框旁。",
]
KEYS = ["S01_start_v2", "S02_start_v2", "S03", "S04", "S05", "S06", "S07_start_v2"]
NAMES = {"gemini": "Gemini娘", "deepseek": "大肥鱼"}
FF = shutil.which("ffmpeg")
if not FF:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()


def read(path):
    return json.loads((EP / path).read_text(encoding="utf-8"))


def selection():
    base = read("audio/compare-xanbox/manifest.json")
    slam = read("audio/S01-slam/manifest.json")["lines"]
    tags = {r["index"]: r for r in read("audio/compare-tags/manifest.json")["lines"]}
    retake = next(r for r in read("audio/compare-rewrite/manifest.json")["comparison"] if r["index"] == 12)
    for r in base["lines"]:
        i = r["index"]
        role, text = r["role"], r["text"]
        src = (EP / "audio/compare-xanbox" / r["file"]).resolve()
        if i <= 6:
            a = slam[i-1]
            role, text, src = a["role"], a["tts"], EP / a["file"]
        elif i == 12:
            text, src = retake["words"], EP / retake["trial"]
        elif i in tags:
            tag = tags[i]
            if tag["voice_id"] != r["voice_id"]:
                raise ValueError(f"第 {i} 句角色音色不一致")
            text, src = tag["text"], EP / tag["file"]
        words = re.sub(r"\[[^]]*\]\s*", "", text).strip()
        name = f'{i:02d}_{r["shot"]}_{NAMES[role]}_{words}.mp3'
        yield dict(i=i, shot=r["shot"], who=NAMES[role], words=words, src=src,
                   name=re.sub(r'[<>:"/\\|?*]', "_", name), pause=r["pause_after_s"])


def pcm(src, slow=False):
    args = [FF, "-v", "error", "-nostdin", "-i", str(src)]
    if slow:
        args += ["-af", "atempo=0.869565"]
    return array("h", subprocess.check_output(args + ["-ar", str(RATE), "-ac", "1", "-f", "s16le", "-"]))


def mp3(path, data):
    subprocess.run([FF, "-n", "-v", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1",
                    "-i", "pipe:0", "-c:a", "libmp3lame", "-b:a", "192k", str(path)],
                   input=data.tobytes(), check=True)


def samples(seconds):
    return round(seconds * RATE)


def silence(n):
    return array("h", [0]) * n


def render(out, rows):
    base = read("audio/compare-xanbox/manifest.json")
    intro = {b["shot"]: b["duration_s"] for b in reversed(base["beats"])}
    fixed = {x["order"]: x["offset_s"] for x in read("audio/S01-slam/manifest.json")["lines"]}
    # 与 10 秒和 14 秒试听的起点及司机语速一致。
    fixed.update({7: 1.55, 8: 4.02, 9: 11.05, 10: 13.38, 11: 17.05, 12: 18.88})
    full = array("h")
    parts = []
    for n, title in enumerate(TITLES, 1):
        shot = f"S{n:02d}"
        track = array("h")
        ready = samples(intro[shot])
        for r in (x for x in rows if x["shot"] == shot):
            i = r["i"]
            buf = pcm(r["src"], i in (8, 10, 12))
            # 按有效发声区间排字幕，保留所有原始采样。已有静音计入停顿。
            active = [j for j, v in enumerate(buf) if abs(v) > 480]
            if not active:
                raise ValueError(f"第 {i} 句无声")
            first, last = active[0], active[-1]+1
            pos = samples(fixed[i]) if i in fixed else max(len(track), ready-first)
            if pos < len(track):
                raise ValueError(f"第 {i} 句录音重叠")
            track.extend(silence(pos-len(track)))
            track.extend(buf)
            r.update(begin=len(full)+pos+first, end=len(full)+pos+last)
            pause = {31: 1.4, 32: 1.25, 33: 1.1}.get(i, r["pause"])
            ready = pos + last + samples(pause)
        target = {1: samples(14), 2: samples(24)}.get(n, ready)
        track.extend(silence(max(0, target-len(track))))
        filename = f"{shot} {title}.mp3"
        mp3(out / SHOTS / filename, track)
        parts.append((shot, title, len(full), filename))
        full.extend(track)
    mp3(out / FULL, full)
    return parts, len(full)


def stamp(t):
    ms = round(t * 1000 / RATE)
    return f"00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    if hashlib.sha256(src.read_bytes()).digest() != hashlib.sha256(dest.read_bytes()).digest():
        raise IOError(f"复制校验失败 {src.name}")


def sources(out, rows):
    for r in rows:
        copy(r["src"], out / LINES / r["name"])
    copy(EP / "assets/scene-car-winter.png", out / ART / "雪天车内.png")
    for key in KEYS + ["S02A_v3_last", "S02_end_v2", "S07_end_far"]:
        copy(EP / "keyframes" / (key+".png"), out / FRAMES / (key+".png"))
    for src, label in [
        ("S01_S02A_v3_native_cut", "00 S01 接 S02A 连看 24秒"),
        ("S01_v2_vidu_q4_720p_14s", "S01 摔门报尾号 14秒"),
        ("S02A_v3_vidu_q4_720p_10s", "S02A 暖风加钱 10秒"),
        ("S06_27_28_29_door_review", "S06 按键拉门 复审样片"),
        ("S07_far_hailuo_h3_768p_5s", "S07 掉门跑远 试拍")]:
        copy(EP / "clips" / (src+".mp4"), out / FILM / (label+".mp4"))
    for src in sorted(EP.rglob("*")):
        if src.relative_to(EP).parts[0] not in {"audio", "clips", "keyframes", "assets"} and src.parent != EP:
            continue
        if src.suffix.lower() in {".md", ".txt", ".html", ".json", ".mp3", ".mp4", ".png", ".jpg", ".py"}:
            copy(src, out / SOURCE / src.relative_to(PROJECT))
    for file in ("visual-voice-cards.md", "usage-dictionary.md", "production-pipeline.md",
                 "characters.md", "rules.md", "lexicon.md"):
        copy(PROJECT / "docs/bible" / file, out / SOURCE / "docs/bible" / file)


WEB = "网页资产库（本集常用）"


def web_assets(out, rows):
    web = out / WEB
    web.mkdir()
    char_root = PROJECT / "assets/characters"
    copy(char_root / "SOURCES_AND_CREDITS.md", out / SOURCE / "assets/characters/SOURCES_AND_CREDITS.md")
    copy(char_root / "SOURCES_AND_CREDITS.md", out / ART / "角色底图来源与署名.md")
    cards = (PROJECT / "docs/bible/visual-voice-cards.md").read_text(encoding="utf-8")
    for role, label in [("gemini", "Gemini娘"), ("deepseek", "大肥鱼"), ("chatgpt", "ChatGPT娘"),
                        ("claude", "Claude娘"), ("doubao", "豆包娘")]:
        active = role in NAMES
        dest = out / ART / label if active else out / ART / "其他角色" / label
        for src in (char_root / role).rglob("*"):
            if src.suffix.lower() not in {".jpg", ".png"}:
                continue
            copy(src, out / SOURCE / src.relative_to(PROJECT))
            kind = {"turnaround-01": "三视图", "expressions-02": "表情图", "sheet-overview": "角色设定",
                    "ep01-winter-driver": "司机冬装", "ep01-winter-passenger-head": "乘客冬装顶盆"}
            if src.stem in kind:
                name = f"{label}_{kind[src.stem]}{src.suffix}"
                copy(src, dest / name)
                if active:
                    copy(src, web / name)
            else:
                copy(src, dest / "其他参考" / (label + "_" + src.name))
        if not active:
            continue
        voice = "xan box" if role == "gemini" else "蓝色大肥鱼"
        text = [f"{label}（{voice}）"]
        solo = array("h")
        for r in rows:
            if r["who"] != label:
                continue
            copy(r["src"], dest / "逐句干声" / r["name"])
            text.append(f'{r["shot"]}  {r["i"]:02d}  {r["words"]}')
            if solo:
                solo.extend(silence(samples(.32)))
            solo.extend(pcm(r["src"]))
        track = dest / f"{label}_{voice}_单人合集.mp3"
        mp3(track, solo)
        copy(track, web / track.name)
        script = dest / f"{label}_全部台词.txt"
        script.write_text("\n".join(text), encoding="utf-8-sig")
        copy(script, web / script.name)
        match = "Gemini 娘" if role == "gemini" else "DeepSeek 娘"
        card = next(x for x in cards.splitlines() if x.startswith("| **" + match))
        (dest / f"{label}_音色来源.txt").write_text(card.replace("**", "").replace("<br>", "\n"), encoding="utf-8-sig")
        # 短参考只取当前音色，避免与早期对比录音混用。
        sample = (3, 8) if role == "gemini" else (7, 9)
        dry = pcm(rows[sample[0]-1]["src"]) + silence(samples(.3)) + pcm(rows[sample[1]-1]["src"])
        clip = dest / f"{label}_{voice}_短干声.mp3"
        mp3(clip, dry)
        copy(clip, web / clip.name)

    for src in (out / FRAMES).glob("*.png"):
        label = {"S01_start_v2": "上车前", "S02_start_v2": "S01实际末帧", "S02A_v3_last": "S02B起拍",
                 "S02_end_v2": "整幕目标图", "S07_start_v2": "下车", "S07_end_far": "远景跑路"}
        copy(src, web / f"{src.stem}_{label.get(src.stem, TITLES[int(src.stem[1:3])-1])}.png")
    copy(out / ART / "雪天车内.png", web / "场景_雪天车内.png")
    copy(out / DOC / "01 当前配音剧本.txt", web / "EP01_完整台本.txt")
    copy(out / FULL, web / "EP01_整集对白.mp3")
    for i, title in enumerate(TITLES, 1):
        shot = f"S{i:02d}"
        script = [f"{shot}  {title}", ACTION[i-1], ""]
        script += [f'{r["who"]}　{r["words"]}' for r in rows if r["shot"] == shot]
        (out / DOC / f"{shot}_{title}.txt").write_text("\n".join(script), encoding="utf-8-sig")
    split = out / SHOTS / "S02 分上下段"
    for file in ("S02A_10s_timing.mp3", "S02B_14s_timing.mp3"):
        copy(EP / "audio" / file, split / file)
    copy(EP / "script.md", out / DOC / "原剧本备查.txt")
    copy(EP / "storyboard.md", out / DOC / "原分镜备查.txt")
    (out / DOC / "分镜动作表.txt").write_text(
        "\n\n".join(f"S{i:02d}  {title}\n{act}" for i, (title, act) in enumerate(zip(TITLES, ACTION), 1)),
        encoding="utf-8-sig")
    copy(out / DOC / "分镜动作表.txt", web / "EP01_分镜动作表.txt")


def write_docs(out, rows, parts, duration):
    doc = out / DOC
    script = ["EP01《这车不能坐（冬日省电版）》", "配音工作版 · Gemini娘（xan box）和大肥鱼（蓝色大肥鱼）"]
    sections = []
    for n, (shot, title, start, filename) in enumerate(parts):
        script.extend(["", f"{shot}  {title}    {stamp(start)[3:8]}", ACTION[n], ""])
        buttons = []
        for r in (x for x in rows if x["shot"] == shot):
            script.append(f'{r["i"]:02d}  {r["who"]}　{r["words"]}')
            buttons.append(f'<div><button data-time="{max(0,r["begin"]/RATE-.08):.4f}">'
                           f'<small>{stamp(r["begin"])[3:8]}　{r["who"]}</small> {escape(r["words"])}</button>'
                           f'<a href="{LINES}/{escape(r["name"])}" download>干声 ↓</a></div>')
        sections.append(f'<section><img src="{FRAMES}/{KEYS[n]}.png" alt="{title}">'
                        f'<article><h2>{shot}　{title}</h2><p>{ACTION[n]}</p>'
                        f'<a href="{SHOTS}/{filename}" download>下载本段 MP3</a>{"".join(buttons)}</article></section>')
    (doc / "01 当前配音剧本.txt").write_text("\n".join(script), encoding="utf-8-sig")
    srt = "".join(f'{r["i"]}\n{stamp(r["begin"])} --> {stamp(r["end"])}\n{r["words"]}\n\n' for r in rows)
    (doc / (Path(FULL).stem+".srt")).write_text(srt, encoding="utf-8-sig")
    with (doc / "逐句对照表.csv").open("w", encoding="utf-8-sig", newline="") as f:
        sheet = csv.writer(f)
        sheet.writerow(["序号", "分镜", "角色", "台词", "开始秒", "结束秒", "干声文件", "原始工程内来源"])
        for r in rows:
            sheet.writerow([r["i"], r["shot"], r["who"], r["words"], round(r["begin"]/RATE, 3),
                            round(r["end"]/RATE, 3), r["name"], r["src"].relative_to(PROJECT).as_posix()])
    old = SOURCE + "/episodes/ep01"
    page = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EP01 · 这车不能坐</title><style>
*{box-sizing:border-box}body{font:16px/1.6 system-ui,sans-serif;background:#101726;color:#f2f6ff;max-width:980px;margin:auto;padding:20px}
h1,h2,p{margin:0 0 10px}h1{font-size:26px}h2{font-size:21px}a{color:#86e2fc;text-underline-offset:4px}
p,small{color:#b8cbe4}header{position:sticky;top:0;padding:10px 0;background:#101726}audio{width:100%;height:42px}
section{display:grid;grid-template-columns:23% 1fr;gap:22px;padding:24px 0;border-top:1px solid #32445e}
img{width:100%;border-radius:10px}article div{display:flex;align-items:center;border-bottom:1px solid #263950}
button{color:inherit;background:none;border:0;flex:1;padding:9px 6px;font:inherit;text-align:left;cursor:pointer}
button:hover,button.active{background:#204461;border-radius:6px}small{display:inline-block;min-width:142px}
div a{font-size:13px;white-space:nowrap;padding-left:8px}
@media(max-width:650px){section{display:block}img{width:23%;float:left;margin:0 14px 12px 0}article div{clear:both}small{display:block}h1{font-size:22px}}
</style><body>"""
    page += f"""<p>EP01　 /　7 镜 · 34 句 · {duration/RATE:.2f} 秒</p><h1>这车不能坐（冬日省电版）</h1>
<p>司机用 xan box，乘客用蓝色大肥鱼。点击台词从该句连播，右侧可另存原始干声。</p>
<a href="{FULL}" download>整集对白 MP3</a>　<a href="{DOC}/01 当前配音剧本.txt">当前剧本</a>　
<a href="{FILM}/00 S01 接 S02A 连看 24秒.mp4">开场原声视频</a>　<a href="{old}/audio/compare-xanbox/EP01_full_xanbox.mp3">旧 B 版</a>　
<a href="{old}/audio/EP01_preview_full_v2.mp3">旧 A 版</a>
<header><audio controls preload="metadata" src="{FULL}"></audio></header>{"".join(sections)}"""
    page += """<script>
const audio=document.querySelector('audio'), lines=[...document.querySelectorAll('button')];
for(const line of lines)line.onclick=()=>{audio.currentTime=Number(line.dataset.time);audio.play()};
audio.ontimeupdate=()=>{let at=lines.findLastIndex(l=>Number(l.dataset.time)<=audio.currentTime);
lines.forEach((l,i)=>l.classList.toggle('active',at===i))};
</script></body></html>"""
    (out / "00 听整集与逐句选听.html").write_text(page, encoding="utf-8")
    note = f"""EP01《这车不能坐（冬日省电版）》
先打开「{WEB}」，里面有可供网页选择的常用素材。主角各有独立的角色图、短干声、单人合辑与台词。
三位未出场角色的图在「{ART}/其他角色」。本集没有她们的录音，音色参考链接见原始工程。
整集对白共 {duration/RATE:.2f} 秒。只需听声音就打开最外层的 MP3。打开旁边的 HTML，可点任一句开始听。
{DOC} 内的文字稿、CSV 和字幕对应这条 MP3。字幕时间按声音起止估算，未逐字精校。
{SHOTS} 内为七段，按顺序无间隙拼接即整集。{LINES} 内 34 句为原录音，文件名按新剧本顺序编号。
S01 换成摔门后报尾号，留足 14 秒。S02 采用 10 秒加 14 秒的节奏，第 08、10、12 句从加速试音放回约 1 倍速。
第 12 句用“我得打方向呀”版。第 25 句保留大肥鱼原声，改词版为司机代读，留在备选。其余同词优先采用新标签录音。
第 29 句后留一秒。整集仅含对白和停顿，未混入视频环境音、音乐或动作音效。未找到独立的 gulumi.wav。
{ART} 和 {FRAMES} 为作画参考。S02A_v3_last 是十秒版的实际末帧，S02_end_v2 是整幕收尾设计。
{FILM} 含开场连看、单镜原片和后段样片，尚无全剧成片。
{old} 内保留 script.md、storyboard.md、EP01_canvas.txt、预览页、配音版本、脚本、工作流和全部试片。
原稿中有历史对白和旧时码。音色资料在 {SOURCE}/docs/bible/visual-voice-cards.md。
"""
    (out / "说明.txt").write_text(note, encoding="utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    out = parser.parse_args().folder.resolve()
    if out.is_relative_to(PROJECT):
        parser.error("请使用工程外的新目录，避免递归复制。")
    rows = list(selection())
    if [r["i"] for r in rows] != list(range(1, 35)):
        raise ValueError("台词数量或顺序异常")
    out.mkdir(parents=True, exist_ok=False)
    for name in [DOC, SHOTS, LINES, ART, FRAMES, FILM]:
        (out / name).mkdir()
    sources(out, rows)
    parts, duration = render(out, rows)
    write_docs(out, rows, parts, duration)
    web_assets(out, rows)
    print(f"完成 {len(rows)} 句，{len(parts)} 镜，共 {duration/RATE:.2f} 秒")


if __name__ == "__main__":
    main()
