#!/usr/bin/env python3
"""生成/重建 HTML 缩略图索引（点击进入单页演示）。"""
from __future__ import annotations
import argparse, html, json, re
from pathlib import Path

def read_title(p: Path) -> str:
    t = p.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'<meta[^>]+name=["\']title["\'][^>]+content=["\']([^"\']+)', t, re.I)
    if m: return html.unescape(m.group(1))
    m = re.search(r'data-title=["\']([^"\']+)', t, re.I)
    if m: return html.unescape(m.group(1))
    m = re.search(r'<title>(.*?)</title>', t, re.I | re.S)
    if m: return html.unescape(m.group(1).strip())
    return re.sub(r"^\d+[-_]", "", p.stem)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--template", default="")
    a = ap.parse_args()
    root = Path(a.project).resolve()
    skill = Path(__file__).resolve().parent.parent
    tpl = Path(a.template) if a.template else (root / "templates" / "deck_index.html")
    if not tpl.exists(): tpl = skill / "templates" / "deck_index.html"
    slides = sorted((root / "slides").glob("*.html"))
    slides = [p for p in slides if not p.name.startswith("_") and p.name != "index.html"]
    meta = {}
    sj = root / "slides.json"
    if sj.exists():
        try: meta = json.loads(sj.read_text(encoding="utf-8"))
        except Exception: pass
    titles = meta.get("titles", {}) if isinstance(meta, dict) else {}
    from PIL import Image
    manifest = []
    for p in slides:
        stem = p.stem
        title = titles.get(stem) or read_title(p)
        thumb_path = root / "thumbs" / f"{stem}.jpg"
        if not thumb_path.exists():
            shot = root / "final-shots" / f"{stem}.png"
            if shot.exists():
                thumb_path.parent.mkdir(parents=True, exist_ok=True)
                im = Image.open(shot).convert("RGB").resize((480, 270), Image.LANCZOS)
                im.save(thumb_path, "JPEG", quality=88)
        thumb = f"thumbs/{stem}.jpg"
        manifest.append({"file": f"slides/{p.name}", "label": title, "thumb": thumb})
    title = meta.get("title", "PPT Sprint Deck") if isinstance(meta, dict) else "PPT Sprint Deck"
    subtitle = meta.get("subtitle", "") if isinstance(meta, dict) else ""
    t = tpl.read_text(encoding="utf-8")
    t = t.replace("{{TITLE}}", html.escape(title)).replace("{{SUBTITLE}}", html.escape(subtitle)).replace("{{COUNT}}", str(len(manifest)))
    t = re.sub(r"window\.DECK_MANIFEST\s*=\s*\[.*?\];", "window.DECK_MANIFEST = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";", t, flags=re.S)
    # 头部文字（面向模板里类似 NIGHT ATLAS / 夜的另一半 的固定文案）
    t = t.replace("NIGHT ATLAS / <b>夜的另一半</b>", f"<b>{html.escape(title)}</b>").replace("18 PAGES · LIGHT POLLUTION", f"{len(manifest)} PAGES")
    (root / "index.html").write_text(t, encoding="utf-8")
    print(f"index.html: {len(manifest)} slides -> {root/'index.html'}")

if __name__ == "__main__":
    main()
