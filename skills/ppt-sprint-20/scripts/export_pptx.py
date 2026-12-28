#!/usr/bin/env python3
"""把 final-shots/*.png 导出为高保真图版 PPTX（16:9，带 alt/备注）。"""
from __future__ import annotations
import argparse, json, re, tempfile
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="final-shots")
    ap.add_argument("--out", default="deck.pptx")
    ap.add_argument("--title", default="")
    ap.add_argument("--notes", default="notes.json")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--quality", type=int, default=88)
    a = ap.parse_args()
    from PIL import Image
    from pptx import Presentation
    from pptx.util import Inches
    import io
    d = Path(a.shots)
    files = sorted([p for p in d.glob("*.png") if re.match(r"^\d+", p.name)])
    if not files:
        raise SystemExit(f"没有 PNG：{d}")
    notes = {}
    np = Path(a.notes)
    if np.exists():
        try:
            raw = json.loads(np.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                notes = {str(k): str(v) for k, v in raw.items()}
            elif isinstance(raw, list):
                notes = {str(i + 1).zfill(2): str(v) for i, v in enumerate(raw)}
        except Exception as e:
            print("notes 读取失败，跳过：", e)
    prs = Presentation()
    prs.slide_width = Inches(13.333333); prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    with tempfile.TemporaryDirectory(prefix="ppt-sprint-") as tmp:
        tmp = Path(tmp)
        for i, p in enumerate(files):
            stem = p.stem
            im = Image.open(p).convert("RGB")
            target = (a.width, round(a.width * 9 / 16))
            if im.size != target:
                im = im.resize(target, Image.LANCZOS)
            jpg = tmp / f"{i+1:02d}.jpg"; im.save(jpg, "JPEG", quality=a.quality, optimize=True)
            slide = prs.slides.add_slide(blank)
            pic = slide.shapes.add_picture(str(jpg), 0, 0, width=prs.slide_width, height=prs.slide_height)
            title = re.sub(r"^\d+-", "", stem).replace("-", " ")
            pic.name = title
            try:
                pic._element.nvPicPr.cNvPr.set("descr", title)
            except Exception:
                pass
            note = notes.get(stem) or notes.get(stem.split("-")[0]) or notes.get(f"{i+1:02d}") or notes.get(str(i+1)) or ""
            if note:
                slide.notes_slide.notes_text_frame.text = note
    out = Path(a.out); prs.save(str(out))
    print(f"pptx: {len(files)} slides -> {out.resolve()} ({out.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
