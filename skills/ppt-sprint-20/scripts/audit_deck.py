#!/usr/bin/env python3
"""媒体 / 禁用词 / 字号审计：给 QA 和 verify 之前的一面镜子。

只读，不修改项目。默认输出人读报告；`--json` 输出机器可读；`--strict` 在发现阻断项时返回 1。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def term_hits(text: str, term: str) -> bool:
    term = term.strip()
    if not term:
        return False
    if re.fullmatch(r"[A-Za-z0-9_.-]+", term):
        return re.search(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", text, re.I) is not None
    return term.casefold() in text.casefold()


def walk_shapes(shapes):
    for shape in shapes:
        yield shape
        if getattr(shape, "shape_type", None) == 6:
            try:
                yield from walk_shapes(shape.shapes)
            except Exception:
                pass


def shape_texts(shapes) -> list[str]:
    texts: list[str] = []
    for shape in walk_shapes(shapes):
        if getattr(shape, "has_text_frame", False):
            texts.append(shape.text_frame.text)
        if getattr(shape, "has_table", False):
            for row in shape.table.rows:
                for cell in row.cells:
                    texts.append(cell.text)
    return texts


def font_sizes(shapes) -> tuple[list[float], int]:
    sizes: list[float] = []
    inherited = 0
    for shape in walk_shapes(shapes):
        frames = []
        if getattr(shape, "has_text_frame", False):
            frames.append(shape.text_frame)
        if getattr(shape, "has_table", False):
            for row in shape.table.rows:
                for cell in row.cells:
                    frames.append(cell.text_frame)
        for frame in frames:
            for paragraph in frame.paragraphs:
                for run in paragraph.runs:
                    if run.font.size is not None:
                        sizes.append(round(run.font.size.pt, 1))
                    else:
                        inherited += 1
    return sizes, inherited


def load_project(args: argparse.Namespace) -> tuple[Path, dict, Path]:
    if args.pptx:
        pptx = Path(args.pptx).expanduser().resolve()
        root = pptx.parent
    else:
        root = Path(args.project).expanduser().resolve()
        meta: dict = {}
        slides_json = root / "slides.json"
        if slides_json.is_file():
            try:
                data = json.loads(slides_json.read_text(encoding="utf-8"))
                if isinstance(data, dict) and isinstance(data.get("meta"), dict):
                    meta = data["meta"]
            except (OSError, json.JSONDecodeError):
                pass
        slug = str(meta.get("slug") or "deck")
        pptx = root / f"{slug}.pptx"
        return root, meta, pptx
    meta = {}
    slides_json = root / "slides.json"
    if slides_json.is_file():
        try:
            data = json.loads(slides_json.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("meta"), dict):
                meta = data["meta"]
        except (OSError, json.JSONDecodeError):
            pass
    return root, meta, pptx


def main() -> int:
    parser = argparse.ArgumentParser(description="审计 PPTX 的媒体、禁用词、字号与备注")
    parser.add_argument("--project", default=".", help="项目目录（默认当前目录）")
    parser.add_argument("--pptx", default="", help="直接指定 PPTX 文件")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    parser.add_argument("--strict", action="store_true", help="有阻断项返回 1")
    args = parser.parse_args()

    root, meta, pptx = load_project(args)
    if not pptx.is_file():
        print(f"ERROR 未找到 PPTX：{pptx}", file=sys.stderr)
        return 2
    try:
        from pptx import Presentation
    except ImportError:
        print("ERROR 需要 python-pptx；请用带 python-pptx 的 Python 运行", file=sys.stderr)
        return 2
    prs = Presentation(str(pptx))

    banned = [str(term).strip() for term in (meta.get("banned_terms") or []) if str(term).strip()]
    pages = []
    font_histogram: dict[str, int] = {}
    banned_hits: list[str] = []
    placeholders: list[str] = []
    total_images = total_media = inherited_runs = 0
    for page, slide in enumerate(prs.slides, 1):
        texts = shape_texts(slide.shapes)
        visible = "\n".join(texts)
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        images = media = 0
        for shape in walk_shapes(slide.shapes):
            st = getattr(shape, "shape_type", None)
            if st == 13:
                images += 1
            if st in (16, 26):
                media += 1
        total_images += images
        total_media += media
        sizes, inherited = font_sizes(slide.shapes)
        inherited_runs += inherited
        for size in sizes:
            key = f"{size:g}"
            font_histogram[key] = font_histogram.get(key, 0) + 1
        for term in banned:
            if term_hits(visible, term):
                banned_hits.append(f"p{page} 正文「{term}」")
            if term_hits(notes, term):
                banned_hits.append(f"p{page} 备注「{term}」")
        for token in ("{{", "}}", "TODO", "TBD", "PENDING", "待填写"):
            if token in visible or token in notes:
                placeholders.append(f"p{page}「{token}」")
        pages.append({
            "page": page,
            "images": images,
            "media": media,
            "has_notes": bool(notes.strip()),
            "text_chars": len(visible),
            "sizes": sizes,
        })

    qa_hash = ""
    qa_path = root / "qa" / "review.md"
    if qa_path.is_file():
        qa_text = qa_path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"SHA256\s*[:：]\s*([0-9a-fA-F]{64})", qa_text)
        qa_hash = match.group(1) if match else ""
    actual_hash = hashlib.sha256(pptx.read_bytes()).hexdigest()
    hash_match = bool(qa_hash) and qa_hash.lower() == actual_hash

    blockers: list[str] = []
    if banned_hits:
        blockers.append(f"禁用词命中：{'; '.join(banned_hits[:8])}")
    if placeholders:
        blockers.append(f"未完成占位符：{'; '.join(placeholders[:8])}")
    policy = meta.get("media_policy") if isinstance(meta.get("media_policy"), dict) else {}
    embedded_items = [
        item for item in (policy.get("items") or [])
        if isinstance(item, dict) and item.get("status") == "embedded"
    ]
    if embedded_items and total_media == 0:
        blockers.append("media_policy 声明 embedded，但整份 PPTX 没有媒体对象")
    if qa_hash and not hash_match:
        blockers.append("qa/review.md 的 SHA256 与当前 PPTX 不一致（签核后文件被改过？）")

    report = {
        "pptx": str(pptx),
        "slides": len(prs.slides),
        "images": total_images,
        "media": total_media,
        "notes_pages": sum(1 for p in pages if p["has_notes"]),
        "inherited_runs": inherited_runs,
        "font_histogram": dict(sorted(font_histogram.items(), key=lambda kv: float(kv[0]))),
        "banned_terms": banned,
        "banned_hits": banned_hits,
        "placeholders": placeholders,
        "media_policy": policy or None,
        "qa_sha256": qa_hash or None,
        "actual_sha256": actual_hash,
        "qa_hash_match": hash_match if qa_hash else None,
        "blockers": blockers,
        "pages": pages,
    }
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"PPTX {pptx}")
        print(f"页数 {len(prs.slides)}；图片 {total_images}；媒体对象 {total_media}；有备注 {report['notes_pages']} 页")
        print("字号分布（run 数）：" + ("，".join(f"{k}pt×{v}" for k, v in report["font_histogram"].items()) or "无"))
        print(f"继承字号 run：{inherited_runs}（未显式设置时由版式/母版决定，需另查模板继承）")
        if banned:
            print("禁用词命中：" + ("；".join(banned_hits) if banned_hits else "无"))
        else:
            print("禁用词：未配置")
        print("占位符：" + ("；".join(placeholders) if placeholders else "无"))
        if policy:
            print("媒体策略：required=" + str(policy.get("required")) +
                  f"；items={len(policy.get('items') or [])}；fallback_approved={policy.get('fallback_approved')}")
        else:
            print("媒体策略：未配置（旧项目 / 未决定）")
        if qa_hash:
            print(f"QA SHA256：{'一致' if hash_match else '不一致'}（QA {qa_hash[:12]}… / 文件 {actual_hash[:12]}…）")
        else:
            print("QA SHA256：未签核")
        if blockers:
            print("阻断项：")
            for item in blockers:
                print("  - " + item)
        else:
            print("阻断项：无")
    return 1 if args.strict and blockers else 0


if __name__ == "__main__":
    sys.exit(main())
