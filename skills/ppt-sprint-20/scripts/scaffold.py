#!/usr/bin/env python3
"""创建 PPT Create 项目骨架；按制作路径与交付契约生成文件。"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TPL = SKILL / "templates"
TRACKS = ("html", "native")
DELIVERABLES = ("pptx", "pdf", "html", "readme")
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def fill(text: str, **kw: object) -> str:
    for key, value in kw.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text


def parse_deliverables(raw: str) -> list[str]:
    items = [item.strip().lower() for item in re.split(r"[,\s]+", raw) if item.strip()]
    if not items:
        raise SystemExit("--deliverables 不能为空")
    invalid = [item for item in items if item not in DELIVERABLES]
    if invalid:
        raise SystemExit(
            f"不支持的交付格式：{', '.join(invalid)}；可选：{', '.join(DELIVERABLES)}"
        )
    result: list[str] = []
    for item in items:
        if item not in result:
            result.append(item)
    return result


def template_text(name: str, fallback: str, **kw: object) -> str:
    path = TPL / name
    text = path.read_text(encoding="utf-8") if path.exists() else fallback
    return fill(text, **kw)


def main() -> int:
    parser = argparse.ArgumentParser(description="创建 PPT 项目（质量优先，无内置倒计时）")
    parser.add_argument("--dir", required=True, help="项目目录")
    parser.add_argument("--title", default="未命名演示")
    parser.add_argument("--subtitle", default="副标题待补充")
    parser.add_argument("--slug", default="deck", help="最终文件名前缀（slug.pptx / slug.pdf）")
    parser.add_argument("--track", choices=TRACKS, default="html",
                        help="制作路径：html（从零设计，图版 PPTX）或 native（套模板/可编辑）")
    parser.add_argument("--deliverables", default="pptx",
                        help="用户要求的交付格式，逗号分隔：pptx,pdf,html,readme（默认只交 pptx）")
    parser.add_argument("--pages", type=int, default=None,
                        help="可选目标页数；不指定则不设定页数上限")
    parser.add_argument("--template", default="", help="可选：复制一份 .pptx/.potx 模板到项目")
    parser.add_argument("--accent", default="#E8A33D", help="HTML 路径的强调色初值")
    parser.add_argument("--banned-terms", default="", help="可选：禁用词/禁用版本号，逗号分隔；写入 meta.banned_terms")
    parser.add_argument("--force", action="store_true", help="目录非空时也继续（不删除已有文件）")
    args = parser.parse_args()

    if not SLUG_RE.fullmatch(args.slug):
        raise SystemExit("--slug 只能包含字母、数字、点、下划线和连字符，且不能以符号开头")
    if args.pages is not None and args.pages < 1:
        raise SystemExit("--pages 必须大于 0")
    deliverables = parse_deliverables(args.deliverables)
    project = Path(args.dir).expanduser().resolve()

    if project.exists() and any(project.iterdir()) and not args.force:
        raise SystemExit(f"目录非空：{project}；如确认继续请加 --force（不会删除已有文件）")
    template_path = Path(args.template).expanduser().resolve() if args.template else None
    if template_path is not None and not template_path.is_file():
        raise SystemExit(f"模板不存在：{template_path}")

    project.mkdir(parents=True, exist_ok=True)
    common_dirs = ["assets/img", "assets/sized", "renders", "qa"]
    track_dirs = ["slides", "final-shots", "templates", ".tmp-pdf", ".tmp-qa"] if args.track == "html" else []
    for name in common_dirs + track_dirs:
        (project / name).mkdir(parents=True, exist_ok=True)

    now = datetime.now()
    date_text = now.strftime("%Y-%m-%d")
    pages_text = str(args.pages) if args.pages is not None else "未指定（由内容决定）"
    deliverables_text = "、".join(deliverables)
    fields = {
        "TITLE": args.title,
        "SUBTITLE": args.subtitle,
        "TRACK": args.track,
        "DELIVERABLES": deliverables_text,
        "PAGES": pages_text,
        "SLUG": args.slug,
        "DATE": date_text,
    }

    copied_template = None
    if template_path is not None:
        copied_template = "template.pptx"
        shutil.copy2(template_path, project / copied_template)

    if args.track == "html":
        for name in ("base.css", "slide.html", "deck_index.html"):
            source = TPL / name
            if not source.exists():
                raise SystemExit(f"缺少 HTML 模板：{source}")
            shutil.copy2(source, project / "templates" / name)
        css = (TPL / "base.css").read_text(encoding="utf-8").replace("#E8A33D", args.accent)
        (project / "slides" / "base.css").write_text(css, encoding="utf-8")

    (project / "brief.md").write_text(
        template_text(
            "brief.md",
            "# 项目 Brief｜{{TITLE}}\n\n- 副标题：{{SUBTITLE}}\n- 制作路径：{{TRACK}}\n- 交付格式：{{DELIVERABLES}}\n",
            **fields,
        ),
        encoding="utf-8",
    )
    (project / "outline.md").write_text(
        template_text(
            "outline.md",
            "# 故事线｜{{TITLE}}\n\n> 先写每页的核心判断，再进入设计。\n",
            **fields,
        ),
        encoding="utf-8",
    )
    (project / "README.md").write_text(
        template_text(
            "README.md",
            "# {{TITLE}}\n\n{{SUBTITLE}}\n\n内部工作版；交付格式：{{DELIVERABLES}}。\n",
            **fields,
        ),
        encoding="utf-8",
    )
    (project / "sources.md").write_text(
        template_text("sources.md", "# 来源与授权\n\n请填写事实来源与图片许可。\n", **fields),
        encoding="utf-8",
    )
    (project / "design-record.md").write_text(
        template_text("design-record.md", "# 设计与方向记录\n\n请填写视觉 tokens 与方向选择。\n", **fields),
        encoding="utf-8",
    )
    (project / "qa" / "review.md").write_text(
        template_text(
            "qa-review.md",
            "# QA 复核｜{{TITLE}}\n\n- 结论：PENDING\n- 独立评审：否\n- 交付件 SHA256：待生成\n",
            **fields,
        ),
        encoding="utf-8",
    )

    banned_terms = [item.strip() for item in args.banned_terms.split(",") if item.strip()]
    meta = {
        "workflow_version": "2.2",
        "title": args.title,
        "subtitle": args.subtitle,
        "slug": args.slug,
        "track": args.track,
        "deliverables": deliverables,
        "target_pages": args.pages,
        "page_budget": {
            "target": args.pages,
            "source": "user" if args.pages is not None else "unset",
            "overage_approved": False,
            "overage_reason": "",
        },
        "banned_terms": banned_terms,
        "typography": {
            "body_pt": 16,
            "emphasis_pt": 18,
            "source": "baseline",
            "override_reason": "",
        },
        "media_policy": {
            "required": None,
            "fallback_approved": False,
            "fallback_reason": "",
            "items": [],
        },
        "subagent_plan": {
            "needed": None,
            "reason": "",
            "agents": [],
            "independent_review": False,
            "independent_review_reason": "",
        },
        "template": copied_template,
        "created_at": now.isoformat(timespec="seconds"),
    }
    (project / "slides.json").write_text(
        json.dumps({"meta": meta, "slides": []}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (project / "notes.json").write_text("{}\n", encoding="utf-8")
    (project / "assets" / "manifest.json").write_text(
        json.dumps({"images": []}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (project / ".gitignore").write_text(
        ".electron/\n.lo-profile/\n.tmp-pdf/\n.tmp-qa/\n.pptx-img/\nrenders/\nfinal-shots/\n",
        encoding="utf-8",
    )

    print(f"已创建：{project}")
    print(f"制作路径：{args.track}；交付契约：{deliverables_text}；目标页数：{pages_text}")
    if copied_template:
        print(f"模板副本：{project / copied_template}")
    print("下一步：")
    print("  1) 先复述目标并编辑 brief.md；缺关键信息时只问一个最重要的问题。")
    print("  2) 写 outline.md，再进入设计 / 制作。")
    if args.track == "native":
        print("  3) 套模板时先运行 inspect_template.py；完成后渲染抽检。")
    else:
        print("  3) 在 slides/ 写页面；渲染后运行 qa_layout.js。")
    print("  3b) 填写 brief / design-record；决定 media_policy 与 subagent_plan；初版后完成 qa/review.md 并写入交付件 SHA256。")
    print(f"  4) 交付前运行：python {SKILL / 'scripts' / 'verify.py'} --project {project}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
