"""Remove a deliberately chosen solid backdrop; requires Pillow, no model downloads."""

import argparse
import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageFilter


def sample_background(source):
    image = source.convert("RGB")
    inset = max(0, min(image.size) // 64)
    side = max(1, min(image.size) // 32)
    samples = []
    for left in (inset, max(0, image.width - inset - side)):
        for top in (inset, max(0, image.height - inset - side)):
            patch = image.crop((left, top, min(image.width, left + side), min(image.height, top + side)))
            data = patch.get_flattened_data() if hasattr(patch, "get_flattened_data") else patch.getdata()
            samples.extend(data)
    return tuple(round(median(pixel[channel] for pixel in samples)) for channel in range(3))


def key_image(source, color, threshold, softness):
    image = source.convert("RGBA")
    pixels = []
    data = image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()
    data = list(data)
    distances = [max(abs(channel - key) for channel, key in zip(pixel[:3], color)) for pixel in data]
    background = Image.new("L", image.size)
    background.putdata([255 if distance <= threshold or pixel[3] == 0 else 0
                        for distance, pixel in zip(distances, data)])
    # Restrict soft matting/despill to a two-pixel boundary band. Dark foreground
    # shading may resemble the key color; recoloring the whole foreground causes
    # artifacts at wrists and ankles even though those pixels are opaque.
    boundary = background.filter(ImageFilter.MaxFilter(5))
    band = boundary.get_flattened_data() if hasattr(boundary, "get_flattened_data") else boundary.getdata()
    for (red, green, blue, original_alpha), distance, near_background in zip(data, distances, band):
        rgb = (red, green, blue)
        alpha = min(1.0, max(0.0, (distance - threshold) / softness)) if near_background else 1.0
        # Undo some backdrop contamination on the soft transition edge.
        if 0 < alpha < 1:
            rgb = tuple(round(min(255, max(0, (channel - (1 - alpha) * key) / alpha)))
                        for channel, key in zip(rgb, color))
        pixels.append((*rgb, round(original_alpha * alpha)))
    image.putdata(pixels)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--color", default="auto", help="Backdrop RGB hex, or auto to sample four corner patches")
    parser.add_argument("--threshold", type=float, default=45)
    parser.add_argument("--softness", type=float, default=80)
    args = parser.parse_args()
    try:
        color = None
        if args.color.lower() != "auto":
            color_text = args.color.removeprefix("#")
            if len(color_text) != 6:
                raise ValueError()
            color = tuple(int(color_text[index:index + 2], 16) for index in (0, 2, 4))
    except ValueError:
        parser.error("--color must be auto or exactly six RGB hex digits")
    if not 0 <= args.threshold <= 255 or not 0 < args.softness <= 255:
        parser.error("threshold must be 0..255 and softness must be >0..255")
    if args.output.suffix.lower() != ".png":
        parser.error("output must be a PNG to preserve alpha")
    if args.output.exists():
        parser.error("output already exists; choose a new filename")
    with Image.open(args.source) as source:
        if color is None:
            color = sample_background(source)
        output = key_image(source, color, args.threshold, args.softness)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation protects pre-existing output even if another process races.
    with args.output.open("xb") as destination:
        output.save(destination, format="PNG")
    alpha = output.getchannel("A")
    print(json.dumps({"output": str(args.output.resolve()), "size": output.size, "background_rgb": color,
                      "alpha_extrema": alpha.getextrema(),
                      "transparent_pixels": alpha.histogram()[0]}))


if __name__ == "__main__":
    main()
