#!/usr/bin/env python3
"""解析 PPTX 模板：尺寸、版式、占位符、示例页与主题，输出 Markdown。"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

EMU_PER_INCH = 914400
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}


def inches(value: object) -> str:
    if value is None:
        return "—"
    try:
        return f"{int(value) / EMU_PER_INCH:.2f}in"
    except (TypeError, ValueError):
        return "—"


def shape_text(shape: object, limit: int = 42) -> str:
    try:
        text = " ".join(shape.text_frame.text.split())
    except (AttributeError, ValueError):
        return ""
    return text if len(text) <= limit else text[: limit - 1] + "…"


def read_theme(template: Path) -> list[dict]:
    themes: list[dict] = []
    try:
        archive = zipfile.ZipFile(template)
    except (OSError, zipfile.BadZipFile):
        return themes
    with archive:
        names = sorted(name for name in archive.namelist() if name.startswith("ppt/theme/theme") and name.endswith(".xml"))
        for name in names:
            try:
                root = ET.fromstring(archive.read(name))
            except ET.ParseError:
                continue
            colors: dict[str, str] = {}
            clr = root.find(".//a:clrScheme", NS)
            if clr is not None:
                for child in clr:
                    key = child.tag.split("}")[-1]
                    value = "?"
                    for node in child:
                        color = node.attrib.get("val") or node.attrib.get("lastClr")
                        if color:
                            value = "#" + color.lower()
                            break
                    colors[key] = value
            fonts: dict[str, str] = {}
            font_scheme = root.find(".//a:fontScheme", NS)
            if font_scheme is not None:
                for kind in ("majorFont", "minorFont"):
                    node = font_scheme.find(f"a:{kind}", NS)
                    if node is None:
                        continue
                    latin = node.find("a:latin", NS)
                    ea = node.find("a:ea", NS)
                    label = "标题字体" if kind == "majorFont" else "正文字体"
                    fonts[label] = (
                        f"latin={latin.attrib.get('typeface', '—') if latin is not None else '—'}；"
                        f"ea={ea.attrib.get('typeface', '—') if ea is not None else '—'}"
                    )
            themes.append({"file": name, "colors": colors, "fonts": fonts})
    return themes


def inspect(template: Path) -> str:
    try:
        from pptx import Presentation
    except ImportError as exc:
        raise SystemExit("缺少 python-pptx；请在安装了 python-pptx 的 Python 环境运行本脚本") from exc

    try:
        prs = Presentation(str(template))
    except Exception as exc:
        raise SystemExit(f"无法读取模板 {template}：{exc}") from exc

    lines: list[str] = [
        f"# 模板审计：{template.name}",
        "",
        f"- 文件：`{template}`",
        f"- Slide size：{inches(prs.slide_width)} × {inches(prs.slide_height)}",
        f"- Slide masters：{len(prs.slide_masters)}",
        f"- Existing slides：{len(prs.slides)}",
        "",
        "> 先把示例页和版式看清楚；删除示例页时不要删除母版 / 版式 / 主题。",
        "",
    ]

    lines.append("## 示例页（Existing slides）")
    if not prs.slides:
        lines.append("- 无（将从版式新建页面）。")
    for idx, slide in enumerate(prs.slides, 1):
        title = ""
        try:
            if slide.shapes.title is not None:
                title = slide.shapes.title.text.replace("\n", " ").strip()
        except (AttributeError, ValueError):
            title = ""
        lines.append(
            f"- 第 {idx} 页：{title or '（无标题）'}；shape 数 {len(slide.shapes)}；layout=`{slide.slide_layout.name}`"
        )
    lines.append("")

    lines.append("## 版式与占位符（Layouts）")
    layout_total = 0
    for master_index, master in enumerate(prs.slide_masters, 1):
        lines.append(f"### Master {master_index}")
        for layout in master.slide_layouts:
            layout_total += 1
            lines.append(f"#### `{layout.name}`")
            placeholders = list(layout.placeholders)
            if not placeholders:
                lines.append("- 无占位符")
            for ph in placeholders:
                pf = ph.placeholder_format
                text = shape_text(ph) if getattr(ph, "has_text_frame", False) else ""
                extra = f"；示例文本=“{text}”" if text else ""
                lines.append(
                    f"- idx={pf.idx}；type={pf.type}；name=`{ph.name}`；"
                    f"x={inches(ph.left)} y={inches(ph.top)} w={inches(ph.width)} h={inches(ph.height)}{extra}"
                )
            non_placeholder_texts = [
                shape_text(shape)
                for shape in layout.shapes
                if shape not in placeholders and shape_text(shape)
            ]
            if non_placeholder_texts:
                lines.append("- 版式静态文字：" + " / ".join(non_placeholder_texts[:5]))
            lines.append("")
    lines.append(f"_Layouts 总数：{layout_total}_")
    lines.append("")

    themes = read_theme(template)
    lines.append("## 主题（Theme）")
    if not themes:
        lines.append("- 未找到 theme XML（模板可能不完整）。")
    for theme in themes:
        lines.append(f"### `{theme['file']}`")
        if theme["colors"]:
            lines.append("- 主题色：")
            for key, value in theme["colors"].items():
                lines.append(f"  - {key}: {value}")
        if theme["fonts"]:
            lines.append("- 主题字体：")
            for key, value in theme["fonts"].items():
                lines.append(f"  - {key}: {value}")
        if not theme["colors"] and not theme["fonts"]:
            lines.append("- 未解析到配色 / 字体信息。")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="解析 PPTX 模板并输出 Markdown 审计")
    parser.add_argument("--template", required=True, help="模板路径（.pptx / .potx）")
    parser.add_argument("--out", default="", help="可选：写入 Markdown 文件")
    args = parser.parse_args()
    template = Path(args.template).expanduser().resolve()
    if not template.is_file():
        raise SystemExit(f"模板不存在：{template}")
    report = inspect(template)
    if args.out:
        out = Path(args.out).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(report, encoding="utf-8")
        print(f"已写入：{out}")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
