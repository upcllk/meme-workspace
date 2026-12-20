"""Build a standalone copy of the EP01 comparison player from local recordings."""
import argparse
import base64
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SLOT = '<script type="application/json" id="embedded">{}</script>'


def build(output: Path) -> None:
    template = (ROOT / "voices.html").read_text(encoding="utf-8")
    if template.count(SLOT) != 1:
        raise ValueError("试听页内嵌位置缺失或重复")

    # Include only recordings explicitly used by the page, never the whole folder.
    audio = ROOT / "audio"
    manifest = json.loads((audio / "EP01_dialogue_manifest_v2.json").read_text(encoding="utf-8"))
    files = {line["file"] for line in manifest["lines"]}
    files.update("compare-xanbox/" + line["file"] for line in manifest["lines"] if line["role"] == "gemini")
    files.update(re.findall(r"'(S06_[\w]+\.mp3)'", template))
    files.update({"EP01_preview_full.mp3", "EP01_preview_full_v2.mp3",
                  "compare-xanbox/EP01_AB_haGemi_then_xanbox.mp3",
                  "compare-xanbox/EP01_full_xanbox.mp3",
                  "compare-xanbox/05_S01_compare.mp3", "compare-xanbox/05_S01_break.mp3"})
    if len(files) != 66:
        raise ValueError(f"预期 66 条录音，实际 {len(files)} 条，请核对页面清单")

    recordings = {}
    for name in sorted(files):
        path = (audio / name).resolve()
        if not path.is_relative_to(audio.resolve()) or not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"缺少有效录音 {name}")
        recordings["audio/" + name] = base64.b64encode(path.read_bytes()).decode("ascii")

    page = template.replace(SLOT, SLOT.replace("{}", json.dumps(recordings)))
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(page)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="尚不存在的 HTML 文件")
    build(parser.parse_args().output)
