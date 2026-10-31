"""Crop one view and composite it onto a white square for ComfyUI reference input."""
import argparse
from pathlib import Path

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--crop", type=int, nargs=4, required=True, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--size", type=int, default=768)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists; choose a new filename")
    if args.size < 64 or args.output.suffix.lower() != ".png":
        parser.error("size must be >=64 and output must be a PNG")
    with Image.open(args.source) as source:
        left, top, right, bottom = args.crop
        if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height):
            parser.error("crop must stay within the source image")
        crop = source.convert("RGBA").crop(tuple(args.crop))
    background = Image.new("RGBA", crop.size, "white")
    background.alpha_composite(crop)
    inset = round(args.size * 0.86)
    background.thumbnail((inset, inset), Image.Resampling.LANCZOS)
    result = Image.new("RGB", (args.size, args.size), "white")
    result.paste(background.convert("RGB"), ((args.size - background.width) // 2, (args.size - background.height) // 2))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as output:
        result.save(output, format="PNG")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
