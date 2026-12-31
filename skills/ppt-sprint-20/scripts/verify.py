#!/usr/bin/env python3
"""按交付契约和制作路径校验交付物与 QA 证据。

只强制用户要求的交付物；内部过程文件缺失只给提示。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

VALID_DELIVERABLES = ("pptx", "pdf", "html", "readme")


def workflow_is_v22(meta: dict) -> bool:
    raw = str(meta.get("workflow_version", "")).strip()
    match = re.match(r"^(\d+)\.(\d+)", raw)
    if not match:
        return False
    return (int(match.group(1)), int(match.group(2))) >= (2, 2)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def shape_texts(shapes) -> list[str]:
    """递归收集文本框、表格和组合形状里的文字。"""
    texts: list[str] = []
    for shape in shapes:
        if getattr(shape, "has_text_frame", False):
            texts.append(shape.text_frame.text)
        if getattr(shape, "has_table", False):
            for row in shape.table.rows:
                for cell in row.cells:
                    texts.append(cell.text)
        if getattr(shape, "shape_type", None) == 6:  # MSO_SHAPE_TYPE.GROUP
            try:
                texts.extend(shape_texts(shape.shapes))
            except Exception:
                pass
    return texts


def slide_texts(slide) -> list[str]:
    return shape_texts(slide.shapes)


def deck_text_map(prs) -> list[tuple[int, str, str]]:
    """返回 (页码, 页面文字, 备注文字)。"""
    rows: list[tuple[int, str, str]] = []
    for index, slide in enumerate(prs.slides, 1):
        visible = "\n".join(slide_texts(slide))
        notes = ""
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text
        rows.append((index, visible, notes))
    return rows


def term_hits(text: str, term: str) -> bool:
    """禁用词匹配：ASCII 词按词边界，中文/符号按子串；大小写不敏感。"""
    term = term.strip()
    if not term:
        return False
    flags = re.IGNORECASE
    if re.fullmatch(r"[A-Za-z0-9_.-]+", term):
        pattern = r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])"
        return re.search(pattern, text, flags) is not None
    return term.casefold() in text.casefold()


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
    parser.add_argument("--legacy", action="store_true",
                        help="旧项目兼容：显式跳过 2.2 严格契约（缺 workflow_version 的旧项目仍自动兼容）")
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
    declared_version = str(meta.get("workflow_version", "")).strip()
    if args.legacy:
        v22 = False
        warns.append("--legacy：按旧契约校验，跳过 2.2 严格项；新项目不应使用。")
    elif declared_version:
        v22 = workflow_is_v22(meta)
        if not v22:
            fails.append(
                f"workflow_version={declared_version!r} 低于 2.2；"
                "新项目请更新，旧项目需显式加 --legacy。"
            )
    elif any(key in meta for key in ("media_policy", "subagent_plan", "banned_terms", "page_budget", "typography")):
        v22 = True
        warns.append("未声明 workflow_version，但存在 2.2 字段；按 2.2 严格契约校验。")
    else:
        v22 = False
        warns.append("未声明 workflow_version，按旧项目兼容；新项目请用 2.2 scaffold 或显式补版本。")

    # 可选的过程文件：不满足交付契约，但提醒质量流程未记录完整。
    brief = root / "brief.md"
    if brief.is_file() and brief.read_text(encoding="utf-8", errors="replace").strip():
        if "{{" in brief.read_text(encoding="utf-8", errors="replace"):
            (fails if v22 else warns).append("brief.md 还有未替换的模板占位符。")
        passes.append("brief.md 存在")
    else:
        (fails if v22 else warns).append("未找到 / 空的 brief.md：目标、受众、边界与交付契约未记录。")
    outline = root / "outline.md"
    if outline.is_file() and outline.read_text(encoding="utf-8", errors="replace").strip():
        passes.append("outline.md 存在")
    else:
        (fails if v22 else warns).append("未找到 / 空的 outline.md：故事线未记录。")
    sources = root / "sources.md"
    if sources.is_file():
        source_text = sources.read_text(encoding="utf-8", errors="replace")
        if "待核验" in source_text or "待填写" in source_text or len(source_text.strip()) < 80:
            (fails if v22 else warns).append("sources.md 已存在，但看起来尚未填写完整来源 / 授权。")
        else:
            passes.append("sources.md 已记录来源")
    else:
        (fails if v22 else warns).append("未找到 sources.md：事实与图片授权未记录。")

    manifest_ok, n_images = check_manifest(root, warns)
    if manifest_ok:
        passes.append(f"素材 manifest 可解析（{n_images} 条；无问题）")
    else:
        fails.append("素材 manifest 授权字段 / 文件不完整")

    n_html = len(html_slides(root)) if track == "html" else 0
    n_png = len(final_shots(root)) if track == "html" else 0
    n_pages: int | None = None
    prs = None
    pptx_path: Path | None = None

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
                    # HTML 图版路径若同时交付 PPTX，也要让 2.2 的禁用词/媒体检查读取它，
                    # 不能因为 track=html 就跳过 PPTX 内容检查。
                    prs = Presentation(str(pptx_path))
                    n_ppt = len(prs.slides)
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
                    prs = Presentation(str(pptx_path))
                    n_ppt = len(prs.slides)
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

    # ---- 2.2 严格契约：页数预算、禁用词、媒体、子 agent、QA 签核 ----
    if v22:
        budget = meta.get("page_budget")
        if not isinstance(budget, dict):
            fails.append("2.2 项目缺 page_budget（页数预算）；请写入 slides.json.meta")
            budget = {}
        target = budget.get("target", meta.get("target_pages"))
        source = str(budget.get("source", "unset"))
        if source == "user" and target is None:
            fails.append("page_budget.source=user 但缺少 target；用户给定预算必须记录目标页数")
        if target is not None and n_pages is not None:
            try:
                target_int = int(target)
            except (TypeError, ValueError):
                fails.append(f"page_budget.target 不是整数：{target!r}")
                target_int = 0
            if target_int and n_pages > target_int:
                approved = bool(budget.get("overage_approved"))
                reason = str(budget.get("overage_reason", "")).strip()
                msg = f"页数预算：{n_pages} 页 > 目标 {target_int} 页"
                if approved and reason:
                    warns.append(msg + f"；已批准：{reason}")
                elif source == "user":
                    fails.append(msg + "（用户给定预算；超页需 overage_approved=true + 理由）")
                else:
                    warns.append(msg + "（自定软目标；建议在 revision.md / page_budget 说明）")
            elif target_int:
                passes.append(f"页数预算：{n_pages} <= {target_int}")

        typography = meta.get("typography")
        if isinstance(typography, dict):
            typo_source = str(typography.get("source", "baseline")).strip() or "baseline"
            override = str(typography.get("override_reason", "")).strip()
            if typo_source != "baseline" and not override:
                fails.append("typography.source 不是 baseline，但 override_reason 为空；字号覆盖需说明理由")
            else:
                passes.append(
                    f"字号基线：正文 {typography.get('body_pt', 16)}pt / 强调 {typography.get('emphasis_pt', 18)}pt"
                    f"（source={typo_source}）"
                )
        elif v22:
            warns.append("未声明 typography；按基线默认 16/18 处理，建议在 slides.json 补齐。")

        banned = meta.get("banned_terms") or []
        if not isinstance(banned, list):
            fails.append("banned_terms 必须是数组")
            banned = []
        banned = [str(term).strip() for term in banned if str(term).strip()]
        if banned:
            hits: list[str] = []
            if prs is not None:
                for page, visible, notes in deck_text_map(prs):
                    for term in banned:
                        if term_hits(visible, term):
                            hits.append(f"p{page} 正文「{term}」")
                        if term_hits(notes, term):
                            hits.append(f"p{page} 备注「{term}」")
            if track == "html":
                for page, html_file in enumerate(html_slides(root), 1):
                    raw = html_file.read_text(encoding="utf-8", errors="replace")
                    visible = re.sub(r"<[^>]+>", " ", raw)
                    for term in banned:
                        if term_hits(visible, term):
                            hits.append(f"p{page} HTML「{term}」")
            if prs is None and track != "html":
                warns.append("配置了 banned_terms，但既无可读取的 pptx 也无 HTML 页面；未自动扫描禁用词")
            else:
                check(not hits, "禁用词为零" + (f"（命中：{'; '.join(hits[:8])}）" if hits else ""))
        else:
            passes.append("banned_terms 为空（未配置禁用词）")

        if prs is not None:
            placeholders: list[str] = []
            for page, visible, notes in deck_text_map(prs):
                for token in ("{{", "}}", "TODO", "TBD", "PENDING", "待填写"):
                    if token in visible or token in notes:
                        placeholders.append(f"p{page}「{token}」")
            check(not placeholders, "正文/备注无未完成占位符" +
                  (f"（{'; '.join(placeholders[:8])}）" if placeholders else ""))

        policy = meta.get("media_policy")
        if not isinstance(policy, dict):
            fails.append("2.2 项目缺 media_policy（媒体清单与降级决定）")
        else:
            required = policy.get("required")
            items = policy.get("items")
            if not isinstance(required, bool):
                fails.append("media_policy.required 必须明确 true/false")
            if not isinstance(items, list):
                fails.append("media_policy.items 必须是列表")
                items = []
            if required is True and not items:
                fails.append("media_policy.required=true 但 items 为空")
            approved = bool(policy.get("fallback_approved"))
            fallback_reason = str(policy.get("fallback_reason", "")).strip()
            media_by_slide: dict[int, int] = {}
            text_by_slide: dict[int, str] = {}
            if prs is not None:
                for page, slide in enumerate(prs.slides, 1):
                    media_by_slide[page] = sum(
                        1 for shape in slide.shapes
                        if getattr(shape, "shape_type", None) in (16, 26)  # MEDIA / WEB_VIDEO
                    )
                text_by_slide = {page: visible for page, visible, _notes in deck_text_map(prs)}
            elif track == "html":
                for page, html_file in enumerate(html_slides(root), 1):
                    raw = html_file.read_text(encoding="utf-8", errors="replace")
                    text_by_slide[page] = re.sub(r"<[^>]+>", " ", raw)

            def label_on_slides(item_label: str, item_slides: object, item_index: int, state: str) -> None:
                if not item_label:
                    fails.append(f"媒体项 {item_index} 为 {state}，但 label 为空；页面必须明确标注")
                    return
                if not isinstance(item_slides, list) or not item_slides:
                    fails.append(f"媒体项 {item_index} 为 {state}，但未指定 slides；无法核对页面标注")
                    return
                try:
                    seen = " ".join(text_by_slide.get(int(s), "") for s in item_slides)
                except (TypeError, ValueError):
                    fails.append(f"媒体项 {item_index} 的 slides 不是整数列表：{item_slides!r}")
                    return
                check(item_label in seen,
                      f"媒体项 {item_index} 的 {state} 标注已出现在第 {item_slides} 页"
                      if item_label in seen else
                      f"媒体项 {item_index} 为 {state}，但第 {item_slides} 页未出现标注「{item_label}」")

            for index, item in enumerate(items, 1):
                if not isinstance(item, dict):
                    fails.append(f"media_policy.items[{index}] 不是对象")
                    continue
                kind = str(item.get("kind", "media"))
                status = item.get("status")
                slides = item.get("slides") or []
                if status not in ("embedded", "placeholder", "poster_only", "static"):
                    fails.append(f"媒体项 {index}（{kind}）status 无效：{status!r}")
                    continue
                if status == "embedded":
                    if track == "html":
                        fails.append(f"媒体项 {index}：HTML 图版路径不能嵌入 {kind}；改 native 或改为占位/静态替代并获同意")
                    elif prs is None:
                        warns.append(f"媒体项 {index}：没有可读取的 pptx，未核验 embed 对象")
                    else:
                        if not isinstance(slides, list) or not slides:
                            fails.append(f"媒体项 {index} 声明 embedded，但未指定 slides")
                        else:
                            try:
                                found = sum(media_by_slide.get(int(s), 0) for s in slides)
                            except (TypeError, ValueError):
                                fails.append(f"媒体项 {index} 的 slides 不是整数列表：{slides!r}")
                                continue
                            check(found > 0, (
                                f"媒体项 {index}（{kind}）已嵌入第 {slides} 页（找到 {found} 个媒体对象）"
                                if found > 0 else
                                f"媒体项 {index}（{kind}）声明 embedded，但第 {slides} 页未发现视频/音频对象（找到 0 个）"
                            ))
                elif status == "poster_only":
                    check(approved and bool(fallback_reason),
                          f"媒体项 {index} 的 poster_only 替代已获用户同意" if approved and fallback_reason
                          else f"媒体项 {index} 为 poster_only，但未获用户同意（需 fallback_approved=true + fallback_reason）")
                    label_on_slides(str(item.get("label", "")).strip(), slides, index, "poster_only")
                elif status == "static":
                    if required is True:
                        fails.append(
                            f"媒体项 {index} 为 static，但 media_policy.required=true；"
                            "必需媒体不能以 static 结项，请 embedded 或经批准降级"
                        )
                elif status == "placeholder":
                    check(approved and bool(fallback_reason),
                          f"媒体项 {index} 的 placeholder 替代已获用户同意" if approved and fallback_reason
                          else f"媒体项 {index} 为 placeholder，但未获用户同意（需 fallback_approved=true + fallback_reason）")
                    label_on_slides(str(item.get("label", "")).strip(), slides, index, "placeholder")

        plan = meta.get("subagent_plan")
        independent_review = False
        if not isinstance(plan, dict):
            fails.append("2.2 项目缺 subagent_plan；请记录本轮是否使用子 agent、理由、分工与独立评审")
        else:
            needed = plan.get("needed")
            reason = str(plan.get("reason", "")).strip()
            agents = plan.get("agents") or []
            independent_review = bool(plan.get("independent_review"))
            if not isinstance(needed, bool):
                fails.append("subagent_plan.needed 必须明确 true/false")
            if not reason:
                fails.append("subagent_plan.reason 不能为空")
            must_use_subagent = bool(
                (n_pages is not None and n_pages >= 8)
                or meta.get("revision")
                or (isinstance(policy, dict) and policy.get("required") is True)
            )
            if needed is False and must_use_subagent:
                fails.append(
                    "本轮触发子 agent 门槛（≥8 页 / 改版 / 必需媒体），"
                    "subagent_plan.needed 不能为 false；请启动独立评审或说明为何不满足门槛"
                )
            if needed is True:
                if not isinstance(agents, list) or not agents:
                    fails.append("subagent_plan.needed=true 但 agents 为空")
                if independent_review:
                    has_independent = any(
                        isinstance(agent, dict) and agent.get("independent") is True for agent in agents
                    )
                    if not has_independent:
                        fails.append("subagent_plan.independent_review=true 但 agents 中没有 independent=true 的评审者")
                    else:
                        passes.append("子 agent 计划：已记录独立评审者")
                else:
                    fails.append(
                        "subagent_plan.needed=true 但 independent_review=false；"
                        "触发门槛时必须有独立评审（无法做则停下告知限制，不能自行降级）"
                    )

        qa_path = root / "qa" / "review.md"
        qa_text = ""
        if not qa_path.is_file():
            fails.append("缺少 qa/review.md（2.2 需 QA 签核，含结论、独立评审、复核人与交付件 SHA256）")
        else:
            qa_text = qa_path.read_text(encoding="utf-8", errors="replace")
            conclusion = re.search(r"结论\s*[:：]\s*([A-Za-z\u4e00-\u9fff]+)", qa_text)
            check(bool(conclusion) and conclusion.group(1) in ("PASS", "通过", "pass"),
                  f"QA 结论为 PASS（实际：{conclusion.group(1) if conclusion else '缺失'}）")
            reviewer = re.search(r"复核人\s*[:：]\s*(.*)", qa_text)
            check(bool(reviewer and reviewer.group(1).strip() not in ("", "待填写", "待定")),
                  f"QA 已填复核人（实际：{reviewer.group(1).strip() if reviewer else '缺失'}）")
            independent = re.search(r"独立评审\s*[:：]\s*(是|否|不适用|N/A)", qa_text, re.I)
            if not independent:
                fails.append("qa/review.md 缺独立评审字段")
            elif independent_review and independent.group(1) != "是":
                fails.append("subagent_plan 声明独立评审，但 qa/review.md 的独立评审不是“是”")
            elif independent.group(1) == "是":
                passes.append("QA 独立评审：是")
            if independent_review:
                ind_person = re.search(r"独立评审人(?:\s*/\s*子\s*agent)?\s*[:：]\s*(.*)", qa_text)
                person = ind_person.group(1).strip() if ind_person else ""
                if not person or person in ("待填写", "待定", "主 agent", "主agent"):
                    fails.append("qa/review.md 缺“独立评审人”；独立评审必须是主 agent 之外的子 agent/人")
                else:
                    passes.append(f"QA 独立评审人：{person}")

            primary: Path | None = None
            for fmt in ("pptx", "pdf", "html"):
                if fmt not in deliverables:
                    continue
                if fmt == "pptx" and (root / f"{slug}.pptx").is_file():
                    primary = root / f"{slug}.pptx"
                elif fmt == "pdf" and (root / f"{slug}.pdf").is_file():
                    primary = root / f"{slug}.pdf"
                elif fmt == "html" and (root / "index.html").is_file():
                    primary = root / "index.html"
                if primary is not None:
                    break
            hashes = re.findall(r"SHA256\s*[:：]\s*([0-9a-fA-F]{64})", qa_text)
            if not hashes:
                fails.append("qa/review.md 缺交付件 SHA256（签核后不得再改文件）")
            elif primary is None:
                warns.append("qa/review.md 写了 SHA256，但找不到主交付件可核对")
            else:
                actual = sha256_file(primary)
                check(hashes[0].lower() == actual,
                      f"QA 签核 SHA256 与主交付件一致（{primary.name}）")

        if meta.get("revision") and not (root / "revision.md").is_file():
            fails.append("meta 声明本轮为改版，但缺少 revision.md")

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
