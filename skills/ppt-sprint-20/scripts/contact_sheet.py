#!/usr/bin/env python3
"""生成 contact sheet（页码/文件名标签）。"""
from __future__ import annotations
import argparse
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", default="final-contact-sheet.jpg")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--width", type=int, default=480)
    ap.add_argument("--label", action="store_true", default=True)
    ap.add_argument("--no-label", dest="label", action="store_false")
    a = ap.parse_args()
    from PIL import Image, ImageDraw, ImageFont
    d = Path(a.input)
    files = sorted([p for p in d.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg") and not p.name.startswith(".")])
    # 同 stem 同时存在 png/jpg 时只留 png
    bystem = {}
    for p in files:
        if p.stem not in bystem or p.suffix.lower() == ".png":
            bystem[p.stem] = p
    files = [bystem[k] for k in sorted(bystem)]
    if not files:
        raise SystemExit(f"没有图片：{d}")
    w = a.width; h = round(w * 9 / 16); gap = 14; lh = 38 if a.label else 0
    cols = max(1, a.cols); rows = (len(files) + cols - 1) // cols
    W = cols * w + (cols + 1) * gap; H = rows * (h + lh) + (rows + 1) * gap
    sheet = Image.new("RGB", (W, H), (16, 16, 18)); dr = ImageDraw.Draw(sheet)
    font = None
    for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"]:
        try: font = ImageFont.truetype(fp, 22); break
        except Exception: pass
    if font is None: font = ImageFont.load_default()
    for i, p in enumerate(files):
        r, c = divmod(i, cols); x = gap + c * (w + gap); y = gap + r * (h + lh + gap)
        im = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS)
        sheet.paste(im, (x, y))
        if a.label:
            dr.text((x, y + h + 6), p.stem, fill=(220, 214, 200), font=font)
    out = Path(a.out); sheet.save(out, quality=90)
    print(f"contact sheet: {len(files)} images, {cols} cols -> {out.resolve()} {sheet.size}")

if __name__ == "__main__":
    main()
