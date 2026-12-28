#!/usr/bin/env python3
"""按编号合并逐页 PDF。"""
from __future__ import annotations
import argparse, re
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".tmp-pdf")
    ap.add_argument("--out", default="deck.pdf")
    ap.add_argument("--title", default="")
    ap.add_argument("--author", default="")
    ap.add_argument("--subject", default="")
    ap.add_argument("--expect", type=int, default=0)
    a = ap.parse_args()
    from pypdf import PdfReader, PdfWriter
    d = Path(a.dir); files = sorted([p for p in d.glob("*.pdf") if re.match(r"^\d+", p.name)], key=lambda p: p.name)
    if a.expect and len(files) != a.expect:
        raise SystemExit(f"页数不符：期望 {a.expect}，实际 {len(files)}（{d}）")
    if not files:
        raise SystemExit(f"没有找到 PDF：{d}")
    w = PdfWriter()
    for p in files:
        r = PdfReader(str(p))
        for page in r.pages:
            w.add_page(page)
    if a.title: w.add_metadata({"/Title": a.title})
    if a.author: w.add_metadata({"/Author": a.author})
    if a.subject: w.add_metadata({"/Subject": a.subject})
    out = Path(a.out)
    with out.open("wb") as f:
        w.write(f)
    print(f"merged {len(files)} pdfs, {len(w.pages)} pages -> {out} ({out.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
