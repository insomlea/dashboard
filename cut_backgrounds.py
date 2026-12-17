#!/usr/bin/env python3
"""Remove white backgrounds, trim, and cap height at 800px. Saves copies only.

Usage: python3 cut_backgrounds.py "/path/to/New Batch"
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

WHITE = 238   # pixels at least this bright (all channels) can count as background
HEIGHT = 800  # matches the finished birds; smaller images are not enlarged


def cut(path):
    img = Image.open(path).convert("RGBA")
    r, g, b, a = img.split()
    darkest = ImageChops.darker(ImageChops.darker(r, g), b)
    mask = darkest.point(lambda p: 255 if p >= WHITE else 0)
    mask.paste(255, (0, 0), a.point(lambda p: 255 if p == 0 else 0))
    # Only remove white that connects to the edge, so eyes and paper stay white
    mask = ImageOps.expand(mask, 1, 255)
    ImageDraw.floodfill(mask, (0, 0), 128)
    mask = mask.crop((1, 1, img.width + 1, img.height + 1))
    keep = mask.point(lambda p: 0 if p == 128 else 255)
    keep = keep.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(ImageChops.darker(a, keep))
    box = img.getchannel("A").point(lambda p: 255 if p > 20 else 0).getbbox()
    img = img.crop(box) if box else img
    if img.height > HEIGHT:
        img = img.resize((round(img.width * HEIGHT / img.height), HEIGHT), Image.LANCZOS)
    return img


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser()
    out = src.parent / (src.name + " cutouts")
    out.mkdir(exist_ok=True)
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"})
    for i, p in enumerate(files, 1):
        cut(p).save(out / (p.stem + ".png"))
        print(f"[{i}/{len(files)}] {p.stem}.png")
    print(f"\nDone! Copies are in: {out}")


if __name__ == "__main__":
    main()
