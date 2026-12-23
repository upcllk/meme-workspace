"""Check the exported cuts and the three saved ComfyUI workflow pairs."""
import json
import os
from pathlib import Path
import re
import subprocess

import av

os.chdir(Path(__file__).resolve().parent)
plan = json.loads(Path("plan.json").read_text(encoding="utf-8-sig"))
for name, cfg in plan.items():
    ui = json.loads(Path(name + ".json").read_text(encoding="utf-8"))
    api = json.loads(Path(name + ".api.json").read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in ui["nodes"]}
    assert len(nodes) == len(ui["nodes"])
    assert len({link[0] for link in ui["links"]}) == len(ui["links"])
    for idx, src, outslot, dst, inslot, kind in ui["links"]:
        assert idx in nodes[src]["outputs"][outslot]["links"], idx
        port = nodes[dst]["inputs"][inslot]
        assert port["link"] == idx, idx
        if str(dst) in api:
            assert api[str(dst)]["inputs"][port["name"]] == [str(src), outslot], idx
    assert nodes[2]["widgets_values"][0] == api["2"]["inputs"]["value"] == cfg["prompt"]
    for i in (10, 15):
        assert api[str(i)]["inputs"]["seed"] == nodes[i]["widgets_values"][1] == cfg["seed"]
    files = [(3, "image", name + ".png"), (58, "audio", name + ".wav")]
    if "last" in cfg:
        files.append((59, "image", cfg["last"]))
    for i, key, filename in files:
        assert nodes[i]["widgets_values"][0] == api[str(i)]["inputs"][key] == filename
        assert (Path("input") / filename).is_file()
    print(name, len(ui["links"]), "links OK")

for doc in Path(".").rglob("*.md"):
    body = doc.read_text(encoding="utf-8-sig")
    assert not re.search(r"[A-Za-z]:[\\/]", body)
    for link in re.findall(r"\]\(([^)]+)\)", body):
        assert (doc.parent / link).exists(), link

exports = {
    "RainPool-02.mp4": (1280, 720, 299),
    "RainPool-02-clean.mp4": (1280, 720, 299),
    "RainPool-02-compare.mp4": (1920, 540, 299),
    "RainPool-01-02.mp4": (1280, 720, 548),
}
for name, cfg in plan.items():
    exports["shots/" + name + ".mp4"] = (1248, 704, cfg["frames"])
for path, (w, h, frames) in exports.items():
    with av.open(path) as media:
        v = media.streams.video[0]
        assert (v.codec_context.width, v.codec_context.height) == (w, h)
        assert v.average_rate == 24 and v.frames == frames, (path, v.average_rate, v.frames)
        assert abs(v.duration * v.time_base - frames / 24) < 0.001
        a = media.streams.audio[0]
        duration = float(a.duration * a.time_base)
        print(path, w, h, frames, round(duration, 4))
        if not path.startswith("shots/"):
            assert abs(duration - frames / 24) < 0.002, duration
    subprocess.run(["ffmpeg", "-loglevel", "error", "-xerror", "-i", path, "-f", "null", "-"],
                   check=True)
