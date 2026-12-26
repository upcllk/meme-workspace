"""按成片帧与素材秒的对应关系变速剪辑。音轨由剪辑者预混。"""

import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

import numpy as np


def probe(path, kind):
    if not path.is_file():
        raise ValueError(f"找不到文件 {path}")
    result = sp.check_output([
        "ffprobe", "-v", "error", "-select_streams", kind + ":0",
        "-show_entries", "stream=width,height,duration,nb_frames", "-of", "json", path,
    ])
    streams = json.loads(result)["streams"]
    if not streams:
        raise ValueError(f"{path} 缺少 {kind} 轨")
    return streams[0]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def prepare(plan, root):
    w, h = plan["size"]
    fps, rate = plan["fps"], plan["sample_fps"]
    require(all(type(v) is int and v > 0 for v in [w, h, fps, rate])
            and not (w % 2 or h % 2), "宽高须为正偶数，帧率须为正整数")
    end = 0
    sources, rows, clips = {}, [], []
    for num, shot in enumerate(plan["shots"], 1):
        tag = f"镜头 {num} {shot['label']}"
        path = (root / shot["source"]).resolve()
        if path not in sources:
            sources[path] = probe(path, "v")
        info = sources[path]
        cw, ch, x, y = shot["crop"]
        require(all(type(v) is int and v >= 0 and v % 2 == 0 for v in (cw, ch, x, y))
                and cw and ch and cw+x <= info["width"] and ch+y <= info["height"],
                tag + " 裁切越界或未对齐偶数像素")
        require(abs(cw*h/(ch*w)-1) < 0.01, tag + " 裁切与输出比例不符")
        frames, seconds = zip(*shot["anchors"])
        require(len(frames) >= 2 and frames[0] == end and seconds[0] >= 0
                and all(type(t) is int for t in frames)
                and all(math.isfinite(s) for s in seconds)
                and all(a < b for seq in (frames, seconds) for a, b in zip(seq, seq[1:])),
                tag + " 与上镜不衔接或锚点未严格递增")
        end = frames[-1]
        # 出点只定义映射边界，实际末帧是 end - 1。
        idx = np.rint(rate * np.interp(np.arange(frames[0], end), frames, seconds)).astype(int)
        require(idx[-1] / rate < float(info["duration"]), tag + " 素材时长不足")
        gamma, sat = float(shot.get("gamma", 1)), float(shot.get("saturation", 1))
        require(0.1 <= gamma <= 10 and 0 <= sat <= 3, tag + " 调色参数超出范围")
        filters = f"crop={cw}:{ch}:{x}:{y},"
        if (gamma, sat) != (1, 1):
            filters += f"eq=gamma={gamma}:saturation={sat},"
        filters += f"scale={w}:{h}:flags=lanczos,setsar=1"
        clips.append((path, idx, filters))
        rows.append([num, round(frames[0]/fps, 3), round(end/fps, 3), frames[0],
                     end, shot["label"], path.name, idx[0]/rate, idx[-1]/rate])
    require(end > 0, "镜头表为空")
    audio = (root / plan["audio"]).resolve()
    require(abs(float(probe(audio, "a")["duration"]) - end/fps) <= 1/fps,
            "混音与画面长度相差超过一帧，请检查片尾原声")
    print(f"{len(sources)} 份素材，{len(rows)} 镜，{end} 帧，{end/fps:.3f} 秒，"
          f"最长镜头 {max(len(idx) for _, idx, _ in clips)/fps:.3f} 秒")
    return clips, rows, audio, end


def emit(pipe, path, idx, filters, rate, frame_bytes):
    # 整秒提前解码，再按统一采样率定位。只缓存当前一帧。
    seek = max(0, int(idx[0]) // rate - 2)
    start = int(idx[0]) - seek*rate
    stop = int(idx[-1]) + 1 - seek*rate
    vf = f"fps={rate},trim=start_frame={start}:end_frame={stop},setpts=PTS-STARTPTS,{filters}"
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-threads", "3", "-ss", str(seek),
           "-i", path, "-an", "-vf", vf, "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"]
    with sp.Popen(cmd, stdout=sp.PIPE) as decoder:
        current = idx[0] - 1
        for number in idx:
            while current < number:
                frame = decoder.stdout.read(frame_bytes)
                require(len(frame) == frame_bytes, f"{path} 解码提前结束")
                current += 1
            pipe.write(frame)
        require(decoder.wait() == 0, f"{path} 解码失败")


def render(plan, output, clips, rows, audio, end):
    table = output.with_name(output.stem + "-实剪镜头表.csv")
    require(output.suffix.lower() == ".mp4", "输出文件名应以 .mp4 结尾")
    require(not output.exists() and not table.exists(), "已有同名成片或镜头表，请换版本名")
    w, h = plan["size"]
    fps = plan["fps"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        movie = Path(tmp) / "out.mp4"
        data = Path(tmp) / "cuts.csv"
        af = ("aresample=48000,alimiter=limit=0.84:attack=5:release=70:level=false:"
              f"latency=true,apad,atrim=end_sample={round(end*48000/fps)}")
        cmd = ["ffmpeg", "-v", "error", "-xerror", "-f", "rawvideo", "-pix_fmt", "yuv420p",
               "-s", f"{w}x{h}", "-framerate", str(fps), "-i", "-", "-i", audio,
               "-map", "0:v:0", "-map", "1:a:0", "-af", af, "-c:a", "aac", "-b:a", "256k",
               "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-g", str(2*fps),
               "-movflags", "+faststart", movie]
        with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
            for path, idx, filters in clips:
                emit(encoder.stdin, path, idx, filters, plan["sample_fps"], w*h*3//2)
            encoder.stdin.close()
            require(encoder.wait() == 0, "编码失败")
        require(int(probe(movie, "v")["nb_frames"]) == end, "输出帧数有误")
        require(abs(float(probe(movie, "a")["duration"]) - end/fps) < 1/fps, "输出音轨长度有误")
        with data.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["镜号", "成片入点秒", "出点秒", "入点帧", "出点帧（不含）",
                             "画面", "来源文件", "素材入点秒", "素材末帧秒"])
            writer.writerows(rows)
        os.link(movie, output)
        os.link(data, table)
    print(output, table, sep="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="剪辑方案 JSON")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="只检查参数和媒体信息")
    action.add_argument("--out", type=Path, help="新版本 MP4 路径")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    prepared = prepare(plan, args.plan.resolve().parent)
    if args.out:
        render(plan, args.out, *prepared)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, sp.CalledProcessError) as exc:
        raise SystemExit(f"剪辑失败，{exc}") from exc
