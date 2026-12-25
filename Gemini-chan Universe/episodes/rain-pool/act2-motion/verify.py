"""Verify both motion inputs, the API/graph pairs and the edited videos."""
from pathlib import Path
import os
import json
import re
import subprocess
import av

os.chdir(Path(__file__).resolve().parent)
for name in ("Raise", "Lower"):
    ui = json.loads(Path(name+".json").read_text(encoding="utf8"))
    api = json.loads(Path(name+".api.json").read_text(encoding="utf8"))
    nodes = {n["id"]: n for n in ui["nodes"]}
    assert len({link[0] for link in ui["links"]}) == len(ui["links"])
    for idx, src, slot, dst, port, kind in ui["links"]:
        assert idx in nodes[src]["outputs"][slot]["links"]
        target = nodes[dst]["inputs"][port]
        assert target["link"] == idx
        if str(dst) in api:
            assert api[str(dst)]["inputs"][target["name"]] == [str(src),slot]
    assert api["4"]["inputs"]["reference_video"] == ["60",0]
    assert api["60"]["inputs"]["file"] == name + ".mp4"
    for i, k in [(3,"image"), (59,"image"), (60,"file"), (58,"audio")]:
        filename = api[str(i)]["inputs"][k]
        assert nodes[i]["widgets_values"][0] == filename
        original = Path("../act2/input" if k == "image" else "input")/filename
        assert original.is_file()
        if k == "image" and (Path("input")/filename).exists():
            assert original.read_bytes() == (Path("input")/filename).read_bytes()
    for i in [10,15]:
        assert nodes[i]["widgets_values"][1] == api[str(i)]["inputs"]["seed"]
    assert nodes[2]["widgets_values"][0] == api["2"]["inputs"]["value"]
    print(name, len(ui["links"]), "connections OK")
for doc in Path(".").rglob("*.md"):
    body = doc.read_text(encoding="utf-8-sig")
    assert not re.search(r"[A-Za-z]:[\\/]", body)
    for link in re.findall(r"\]\(([^)]+)\)", body):
        assert (doc.parent / link).exists(), link
exports = {
    "Motion.mp4": (1280,720,299,True),
    "Motion-clean.mp4": (1280,720,299,True),
    "Guide.mp4": (1920,540,112,False),
    "Compare.mp4": (1920,540,312,True),
}
for name in ("Raise","Lower"):
    exports["input/"+name+".mp4"] = (640,360,56,False)
    exports["shots/"+name+".mp4"] = (1248,704,56,True)
for path,(w,h,count,sound) in exports.items():
    with av.open(path) as media:
        v = media.streams.video[0]
        print(path, v.codec_context.width, v.codec_context.height, v.frames, float(v.duration*v.time_base))
        assert (v.codec_context.width,v.codec_context.height) == (w,h)
        assert v.average_rate == 24 and v.frames == count
        assert abs(v.duration*v.time_base-count/24)<0.001
        assert bool(media.streams.audio)==sound
        if sound:
            a = media.streams.audio[0]
            assert abs(a.duration*a.time_base-count/24)<0.002
    subprocess.run(["ffmpeg","-loglevel","error","-xerror","-i",path,"-f","null","-"],check=True)
