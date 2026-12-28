#!/usr/bin/env python3
"""按交付契约和制作路径校验交付物与 QA 证据。

只强制用户要求的交付物；内部过程文件缺失只给提示。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VALID_DELIVERABLES = ("pptx", "pdf", "html", "readme")


def parse_deliverables(raw: object) -> list[str]:
    if isinstance(raw, str):
        items = [item.strip().lower() for item in re.split(r"[,\s]+", raw) if item.strip()]
    elif isinstance(raw, (list, tuple)):
        items = [str(item).strip().lower() for item in raw if str(item).strip()]
    else:
        items = []
    if not items:
        items = ["pptx"]
    result: list[str] = []
    for item in items:
        if item not in result:
            result.append(item)
    return result


def html_slides(root: Path) -> list[Path]:
    slides = root / "slides"
    if not slides.is_dir():
        return []
    return sorted(
        path
        for path in slides.glob("*.html")
        if not path.name.startswith("_") and path.name != "index.html"
    )


def final_shots(root: Path) -> list[Path]:
    shots = root / "final-shots"
    if not shots.is_dir():
        return []
    return sorted(path for path in shots.glob("*.png") if re.match(r"^\d+", path.name))


def check_manifest(root: Path, warns: list[str]) -> tuple[bool, int]:
    """校验 assets/manifest.json；空清单通过。"""
    manifest_path = root / "assets" / "manifest.json"
    if not manifest_path.is_file():
        warns.append("未找到 assets/manifest.json；如有图片，必须在 sources.md 中写清来源与许可。")
        return True, 0
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        warns.append(f"无法解析 assets/manifest.json：{exc}")
        return False, 0
    images = data.get("images", data) if isinstance(data, dict) else data
    if isinstance(images, dict):
        images = list(images.values())
    if not isinstance(images, list):
        warns.append("assets/manifest.json 的 images 不是列表")
        return False, 0
    bad: list[str] = []
    for item in images:
        if not isinstance(item, dict):
            bad.append("存在非对象条目")
            continue
        name = str(item.get("file", "?"))
        for field in ("file", "license", "source_url", "author"):
            if not item.get(field):
                bad.append(f"{name} 缺 {field}")
        file_value = str(item.get("file", ""))
        if file_value:
            candidates = [
                root / "assets" / "img" / file_value,
                root / file_value,
                root / "assets" / file_value,
            ]
            if not any(candidate.is_file() for candidate in candidates):
                bad.append(f"{file_value} 文件不存在")
    if bad:
        warns.append(f"素材 manifest 授权字段 / 文件有问题（{len(bad)} 项）：" + "；".join(bad[:5]))
        return False, len(images)
    return True, len(images)


def print_report(root: Path, fails: list[str], warns: list[str], passes: list[str]) -> int:
    print(f"PROJECT {root}")
    for line in passes:
        print("PASS " + line)
    if warns:
        print("\nWARNINGS")
        for line in warns:
            print("  - " + line)
    if fails:
        print("\nFAILURES")
        for line in fails:
            print("FAIL " + line)
        print(f"\nRESULT: FAIL ({len(fails)} 项)")
        return 1
    print("\nRESULT: PASS")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="按交付契约校验 PPT 项目")
    parser.add_argument("--project", default=".", help="项目目录")
    parser.add_argument("--slug", default="", help="覆盖 slides.json 的文件名前缀")
    parser.add_argument("--track", choices=("auto", "html", "native"), default="auto",
                        help="覆盖 slides.json 的制作路径；auto 时从 meta 或目录推断")
    parser.add_argument("--deliverables", default="",
                        help="覆盖交付契约，逗号分隔：pptx,pdf,html,readme")
    parser.add_argument("--min-pages", type=int, default=1, help="最少页数（默认 1）")
    parser.add_argument("--max-pages", type=int, default=0, help="最多页数；0 表示不设上限")
    args = parser.parse_args()

    root = Path(args.project).expanduser().resolve()
    passes: list[str] = []
    warns: list[str] = []
    fails: list[str] = []

    def check(condition: bool, message: str) -> bool:
        if condition:
            passes.append(message)
            return True
        fails.append(message)
        return False

    if not root.is_dir():
        return print_report(root, [f"项目目录不存在：{root}"], [], [])

    meta: dict = {}
    slides_path = root / "slides.json"
    if slides_path.is_file():
        try:
            data = json.loads(slides_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                meta = data.get("meta") if isinstance(data.get("meta"), dict) else data
        except (OSError, json.JSONDecodeError) as exc:
            warns.append(f"无法解析 slides.json：{exc}")
    else:
        warns.append("未找到 slides.json；按默认交付契约（pptx）推断检查。")

    slug = args.slug or str(meta.get("slug") or "deck")
    raw_deliverables = args.deliverables or meta.get("deliverables") or "pptx"
    deliverables = parse_deliverables(raw_deliverables)
    invalid = [item for item in deliverables if item not in VALID_DELIVERABLES]
    if invalid:
        return print_report(root, [f"未知交付格式：{', '.join(invalid)}"], warns, passes)

    track = args.track
    if track == "auto":
        declared = meta.get("track")
        if declared in ("html", "native"):
            track = declared
        else:
            track = "html" if (root / "slides").is_dir() else "native"
    if meta.get("track") and meta.get("track") not in ("html", "native"):
        warns.append(f"slides.json 的 track 无效（{meta.get('track')}）；按 {track} 检查。")

    print(f"CONTRACT track={track} deliverables={','.join(deliverables)} slug={slug}")

    # 可选的过程文件：不满足交付契约，但提醒质量流程未记录完整。
    brief = root / "brief.md"
    if brief.is_file() and brief.read_text(encoding="utf-8", errors="replace").strip():
        if "{{" in brief.read_text(encoding="utf-8", errors="replace"):
            warns.append("brief.md 还有未替换的模板占位符。")
        passes.append("brief.md 存在")
    else:
        warns.append("未找到 / 空的 brief.md：目标、受众、边界与交付契约未记录。")
    outline = root / "outline.md"
    if outline.is_file() and outline.read_text(encoding="utf-8", errors="replace").strip():
        passes.append("outline.md 存在")
    else:
        warns.append("未找到 / 空的 outline.md：故事线未记录。")
    sources = root / "sources.md"
    if sources.is_file():
        source_text = sources.read_text(encoding="utf-8", errors="replace")
        if "待核验" in source_text or "待填写" in source_text or len(source_text.strip()) < 80:
            warns.append("sources.md 已存在，但看起来尚未填写完整来源 / 授权。")
        else:
            passes.append("sources.md 已记录来源")
    else:
        warns.append("未找到 sources.md：事实与图片授权未记录。")

    manifest_ok, n_images = check_manifest(root, warns)
    if manifest_ok:
        passes.append(f"素材 manifest 可解析（{n_images} 条；无问题）")
    else:
        fails.append("素材 manifest 授权字段 / 文件不完整")

    n_html = len(html_slides(root)) if track == "html" else 0
    n_png = len(final_shots(root)) if track == "html" else 0
    n_pages: int | None = None

    def check_page_bounds(count: int, label: str) -> None:
        if args.min_pages > 0:
            check(count >= args.min_pages, f"{label} 页数 {count} >= 最少 {args.min_pages}")
        if args.max_pages > 0:
            check(count <= args.max_pages, f"{label} 页数 {count} <= 最多 {args.max_pages}")

    if track == "html":
        check(n_html > 0, f"slides HTML 数 = {n_html}（应大于 0）")
        check(n_html == n_png, f"slides HTML 数 {n_html} == final-shots PNG 数 {n_png}")
        if n_html:
            n_pages = n_html
            check_page_bounds(n_html, "HTML")

        # HTML QA 证据（制作路径必需，不是交付格式）
        qa_candidates = [root / ".tmp-qa" / "layout-report.json", root / "layout-report.json"]
        qa_path = next((path for path in qa_candidates if path.is_file()), None)
        if qa_path is None:
            fails.append("缺少 layout-report.json（请先运行 qa_layout.js）")
        else:
            try:
                report = json.loads(qa_path.read_text(encoding="utf-8"))
                pages = report.get("pages", []) if isinstance(report, dict) else []
                p0 = sum(int(page.get("p0", 0)) for page in pages if isinstance(page, dict))
                check(p0 == 0, f"layout-report P0 为 0（实际 {p0}）")
                check(len(pages) == n_html, f"layout-report 页数 {len(pages)} == HTML 数 {n_html}")
            except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
                fails.append(f"无法解析 layout-report：{exc}")

        # HTML 内部资源自包含
        external: list[str] = []
        missing: list[str] = []
        for html_file in html_slides(root):
            text = html_file.read_text(encoding="utf-8", errors="replace")
            for match in re.finditer(r'<img[^>]+src=["\']([^"\']+)', text, re.I):
                src = match.group(1)
                if re.match(r"^https?://", src, re.I):
                    external.append(f"{html_file.name}: {src}")
                elif not src.startswith("data:") and not (html_file.parent / src.split("?")[0]).is_file():
                    missing.append(f"{html_file.name}: {src}")
            for match in re.finditer(r'url\(["\']?(https?://[^"\')]+)', text, re.I):
                external.append(f"{html_file.name}: {match.group(1)}")
        check(not external, f"HTML 无外部图片/字体依赖（发现 {len(external)} 个）")
        check(not missing, f"HTML 本地图片路径均存在（{len(missing)} 个缺失）")
        for item in (external + missing)[:5]:
            warns.append("  " + item)

        # 按交付契约检查
        if "html" in deliverables:
            index = root / "index.html"
            if check(index.is_file(), "交付 html：存在 index.html"):
                text = index.read_text(encoding="utf-8", errors="replace")
                match = re.search(r"window\.DECK_MANIFEST\s*=\s*(\[.*?\]);", text, re.S)
                if match:
                    try:
                        manifest = json.loads(match.group(1))
                        check(len(manifest) == n_html, f"index manifest {len(manifest)} == HTML 数 {n_html}")
                        bad_refs: list[str] = []
                        for item in manifest:
                            for key in ("file", "thumb"):
                                value = item.get(key, "") if isinstance(item, dict) else ""
                                if not value or not (root / value).is_file():
                                    bad_refs.append(str(value or "?"))
                        check(not bad_refs, f"index 引用文件存在（{len(bad_refs)} 个缺失）")
                    except (ValueError, TypeError) as exc:
                        fails.append(f"无法解析 index manifest：{exc}")
                else:
                    warns.append("index.html 未发现 DECK_MANIFEST；未自动核对缩略图引用。")
        if "pptx" in deliverables:
            pptx_path = root / f"{slug}.pptx"
            if check(pptx_path.is_file(), f"交付 pptx：存在 {slug}.pptx"):
                try:
                    from pptx import Presentation
                    n_ppt = len(Presentation(str(pptx_path)).slides)
                    check(n_ppt == n_html, f"PPTX 页数 {n_ppt} == HTML 数 {n_html}")
                except ImportError:
                    fails.append("缺少 python-pptx，无法校验 PPTX")
                except Exception as exc:
                    fails.append(f"无法读取 {slug}.pptx：{exc}")
        if "pdf" in deliverables:
            pdf_path = root / f"{slug}.pdf"
            if check(pdf_path.is_file(), f"交付 pdf：存在 {slug}.pdf"):
                try:
                    from pypdf import PdfReader
                    n_pdf = len(PdfReader(str(pdf_path)).pages)
                    check(n_pdf == n_html, f"PDF 页数 {n_pdf} == HTML 数 {n_html}")
                except ImportError:
                    fails.append("缺少 pypdf，无法校验 PDF")
                except Exception as exc:
                    fails.append(f"无法读取 {slug}.pdf：{exc}")

    if track == "native":
        n_ppt: int | None = None
        if "pptx" in deliverables:
            pptx_path = root / f"{slug}.pptx"
            if check(pptx_path.is_file(), f"交付 pptx：存在 {slug}.pptx"):
                try:
                    from pptx import Presentation
                    n_ppt = len(Presentation(str(pptx_path)).slides)
                    check(n_ppt > 0, f"PPTX 页数 = {n_ppt}（应大于 0）")
                    n_pages = n_ppt
                    check_page_bounds(n_ppt, "PPTX")
                except ImportError:
                    fails.append("缺少 python-pptx，无法校验 PPTX")
                except Exception as exc:
                    fails.append(f"无法读取 {slug}.pptx：{exc}")
        if "pdf" in deliverables:
            pdf_path = root / f"{slug}.pdf"
            if check(pdf_path.is_file(), f"交付 pdf：存在 {slug}.pdf"):
                try:
                    from pypdf import PdfReader
                    n_pdf = len(PdfReader(str(pdf_path)).pages)
                    if n_ppt is not None:
                        check(n_pdf == n_ppt, f"PDF 页数 {n_pdf} == PPTX 页数 {n_ppt}")
                    if n_pages is None:
                        n_pages = n_pdf
                        check_page_bounds(n_pdf, "PDF")
                except ImportError:
                    fails.append("缺少 pypdf，无法校验 PDF")
                except Exception as exc:
                    fails.append(f"无法读取 {slug}.pdf：{exc}")
        if "html" in deliverables:
            index = root / "index.html"
            check(index.is_file() and index.stat().st_size > 0, "交付 html：存在非空 index.html")
        if meta.get("template") and not (root / "template-audit.md").is_file():
            warns.append("meta 声明了模板，但未找到 template-audit.md；建议先审计模板。")

    if "readme" in deliverables:
        readme = root / "README.md"
        check(readme.is_file() and readme.read_text(encoding="utf-8", errors="replace").strip() != "",
              "交付 readme：存在非空 README.md")
    else:
        if (root / "README.md").is_file():
            warns.append("README.md 为内部工作版，未列入交付契约；不要在交付回复中把它当成交付物。")

    if n_pages is not None:
        passes.append(f"页面数：{n_pages}")

    return print_report(root, fails, warns, passes)


if __name__ == "__main__":
    sys.exit(main())
