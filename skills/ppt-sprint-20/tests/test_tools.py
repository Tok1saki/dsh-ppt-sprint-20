#!/usr/bin/env python3
"""离线工具测试：不调用 Electron、不访问网络，不修改真实交付项目。"""
from __future__ import annotations

import base64
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from pypdf import PdfWriter
from pptx import Presentation
from pptx.util import Inches, Pt

SKILL = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"
PY = sys.executable

# 1x1 PNG
PIXEL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def run(script: str, *args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, str(SCRIPTS / script), *[str(a) for a in args]],
        capture_output=True,
        text=True,
    )


def make_pptx(path: Path, pages: int = 1) -> None:
    prs = Presentation()
    blank = prs.slide_layouts[6]
    for index in range(pages):
        slide = prs.slides.add_slide(blank)
        box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(1))
        box.text_frame.text = f"Test slide {index + 1}"
    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)


def make_text_pptx(path: Path, pages: int = 1, text: str | None = None, movie: bool = False) -> None:
    prs = Presentation()
    blank = prs.slide_layouts[6]
    for index in range(pages):
        slide = prs.slides.add_slide(blank)
        box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(1))
        box.text_frame.text = text if text is not None else f"Test slide {index + 1}"
        for run in box.text_frame.paragraphs[0].runs:
            run.font.size = Pt(16)
        if movie and index == 0:
            video = path.parent / "tiny.mp4"
            video.write_bytes(b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom")
            slide.shapes.add_movie(str(video), Inches(1), Inches(3), Inches(2), Inches(1), mime_type="video/mp4")
    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)


def make_pdf(path: Path, pages: int = 1) -> None:
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=720, height=405)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as fh:
        writer.write(fh)


def write_meta(project: Path, **meta: object) -> None:
    project.mkdir(parents=True, exist_ok=True)
    data = {"meta": {"slug": "deck", "track": "native", "deliverables": ["pptx"], **meta}, "slides": []}
    (project / "slides.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def add_process_notes(project: Path) -> None:
    (project / "brief.md").write_text("# Brief\n\n受众：测试。目标：验证流程。交付：pptx。\n", encoding="utf-8")
    (project / "outline.md").write_text("# Outline\n\n1. 结论先行。\n2. 证据与边界。\n", encoding="utf-8")
    (project / "sources.md").write_text(
        "# 来源\n\n所有数字来自合成测试数据；图片为本地自造占位。授权：测试用；"
        "本文件仅用于离线自动化验证，不代表真实交付依据。"
        "数据来源、统计口径、样本数量与未验证项均应在真实项目中逐条登记，便于复核。\n",
        encoding="utf-8",
    )
    (project / "README.md").write_text("# Internal working README\n\nNot a requested deliverable.\n", encoding="utf-8")


def write_qa(project: Path, slug: str = "deck", *, conclusion: str = "PASS",
             independent: str = "是", reviewer: str = "测试复核", include_hash: bool = True) -> None:
    (project / "qa").mkdir(parents=True, exist_ok=True)
    pptx = project / f"{slug}.pptx"
    actual = hashlib.sha256(pptx.read_bytes()).hexdigest() if pptx.is_file() else "0" * 64
    rows = [
        "# QA 复核",
        "",
        f"- 结论：{conclusion}",
        f"- 独立评审：{independent}",
        "- 独立评审人：" + ("reviewer" if independent == "是" else "不适用"),
        "- 复核人：" + reviewer,
        f"- 交付件：{slug}.pptx",
    ]
    if include_hash:
        rows.append(f"- SHA256：{actual}")
    (project / "qa" / "review.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def make_v22_project(project: Path, pages: int = 2, text: str | None = None,
                     movie: bool = False, *, banned: list[str] | None = None,
                     media_policy: dict | None = None,
                     subagent_plan: dict | None = None,
                     page_budget: dict | None = None,
                     qa_kwargs: dict | None = None) -> None:
    project.mkdir(parents=True, exist_ok=True)
    make_text_pptx(project / "deck.pptx", pages, text=text, movie=movie)
    add_process_notes(project)
    meta = {
        "workflow_version": "2.2",
        "page_budget": page_budget if page_budget is not None else {
            "target": pages, "source": "user", "overage_approved": False, "overage_reason": ""
        },
        "banned_terms": banned or [],
        "media_policy": media_policy if media_policy is not None else {
            "required": False, "fallback_approved": False, "fallback_reason": "", "items": []
        },
        "subagent_plan": subagent_plan if subagent_plan is not None else {
            "needed": True,
            "reason": "测试需要独立评审",
            "agents": [{"name": "reviewer", "role": "独立评审", "scope": "只读", "independent": True}],
            "independent_review": True,
            "independent_review_reason": "",
        },
    }
    write_meta(project, **meta)
    write_qa(project, **(qa_kwargs or {}))


def make_html_project(project: Path, pages: int = 2, pptx_pages: int | None = None) -> None:
    """构造最小 HTML 路径项目，用于验证交付契约和 QA 门禁。"""
    for name in ("slides", "final-shots", "assets/img", ".tmp-qa", "renders"):
        (project / name).mkdir(parents=True, exist_ok=True)
    (project / "assets/img/pixel.png").write_bytes(PIXEL_PNG)
    for index in range(1, pages + 1):
        stem = f"{index:02d}-test"
        (project / "slides" / f"{stem}.html").write_text(
            "<!doctype html><html><head><meta charset='utf-8'><link rel='stylesheet' href='base.css'></head>"
            f"<body class='slide'><div class='stage'><h1>Page {index}</h1>"
            "<img src='../assets/img/pixel.png' alt='pixel'></div></body></html>",
            encoding="utf-8",
        )
        (project / "slides/base.css").write_text(".slide { width: 1600px; height: 900px; }\n", encoding="utf-8")
        (project / "final-shots" / f"{stem}.png").write_bytes(PIXEL_PNG)
    (project / ".tmp-qa/layout-report.json").write_text(
        json.dumps({"pages": [{"p0": 0} for _ in range(pages)]}), encoding="utf-8"
    )
    make_pptx(project / "deck.pptx", pages if pptx_pages is None else pptx_pages)
    write_meta(project, track="html", deliverables=["pptx"], slug="deck")
    add_process_notes(project)


class ScaffoldTests(unittest.TestCase):
    def test_native_scaffold_with_template_and_contract(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            template = root / "brand.pptx"
            make_pptx(template)
            project = root / "project"
            result = run(
                "scaffold.py", "--dir", project, "--title", "测试报告", "--slug", "report",
                "--track", "native", "--template", template, "--deliverables", "pptx,readme",
                "--pages", "6",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for name in ("brief.md", "outline.md", "README.md", "sources.md", "design-record.md",
                         "slides.json", "notes.json", "template.pptx", "assets/manifest.json",
                         "qa/review.md"):
                self.assertTrue((project / name).is_file(), name)
            self.assertFalse((project / "slides").exists())
            self.assertFalse((project / "final-shots").exists())
            meta = json.loads((project / "slides.json").read_text(encoding="utf-8"))["meta"]
            self.assertEqual(meta["slug"], "report")
            self.assertEqual(meta["track"], "native")
            self.assertEqual(meta["deliverables"], ["pptx", "readme"])
            self.assertEqual(meta["target_pages"], 6)
            self.assertEqual(meta["workflow_version"], "2.2")
            self.assertEqual(meta["page_budget"]["target"], 6)
            self.assertEqual(meta["page_budget"]["source"], "user")
            self.assertIsNone(meta["media_policy"]["required"])
            self.assertIsNone(meta["subagent_plan"]["needed"])
            self.assertEqual(meta["template"], "template.pptx")
            self.assertIn("测试报告", (project / "brief.md").read_text(encoding="utf-8"))

    def test_html_scaffold_defaults_to_pptx_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "project"
            result = run("scaffold.py", "--dir", project, "--track", "html", "--title", "零模板")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            meta = json.loads((project / "slides.json").read_text(encoding="utf-8"))["meta"]
            self.assertEqual(meta["deliverables"], ["pptx"])
            self.assertIsNone(meta["target_pages"])
            for name in ("slides/base.css", "slides", "final-shots", "templates/slide.html", ".tmp-qa"):
                self.assertTrue((project / name).exists(), name)
            self.assertIn("pptx", (project / "brief.md").read_text(encoding="utf-8"))
            self.assertFalse((project / "template.pptx").exists())

    def test_bad_deliverable_and_nonempty_dir(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "project"
            bad = run("scaffold.py", "--dir", project, "--deliverables", "keynote")
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("不支持的交付格式", bad.stdout + bad.stderr)
            (project).mkdir()
            (project / "keep.txt").write_text("existing", encoding="utf-8")
            blocked = run("scaffold.py", "--dir", project)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("目录非空", blocked.stdout + blocked.stderr)
            forced = run("scaffold.py", "--dir", project, "--force", "--track", "native")
            self.assertEqual(forced.returncode, 0, forced.stdout + forced.stderr)
            self.assertEqual((project / "keep.txt").read_text(encoding="utf-8"), "existing")


class PlanTests(unittest.TestCase):
    def test_no_budget_has_no_hard_deadline_and_writes_report(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            result = run("plan.py", "start", "--dir", project)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("未设置", result.stdout)
            self.assertNotIn("软预算：20", result.stdout)
            state = json.loads((project / ".ppt-state.json").read_text(encoding="utf-8"))
            self.assertIsNone(state["budget_minutes"])
            self.assertEqual(state["current_stage"], "brief")
            step = run("plan.py", "checkpoint", "storyline", "--dir", project, "--note", "大纲定稿")
            self.assertEqual(step.returncode, 0, step.stdout + step.stderr)
            state = json.loads((project / ".ppt-state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["current_stage"], "storyline")
            self.assertEqual(state["done"], ["brief", "evidence"])
            done = run("plan.py", "finish", "--dir", project, "--write-report")
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertTrue((project / "production-log.md").is_file())
            self.assertIn("时间预算：未设置", (project / "production-log.md").read_text(encoding="utf-8"))
            state = json.loads((project / ".ppt-state.json").read_text(encoding="utf-8"))
            self.assertIsNotNone(state["finished_at"])
            self.assertEqual(state["current_stage"], "delivery")
            self.assertEqual(state["done"], ["brief", "evidence", "storyline", "design", "production", "review", "delivery"])

    def test_soft_budget_warns_only_when_over(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            started = run("plan.py", "start", "--dir", project, "--budget-minutes", "12")
            self.assertEqual(started.returncode, 0, started.stdout + started.stderr)
            self.assertIn("软预算：12 分钟", started.stdout)
            self.assertIn("软约束", started.stdout)
            state_path = project / ".ppt-state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["started_at"] = (datetime.now().astimezone() - timedelta(minutes=20)).isoformat(timespec="seconds")
            state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            overdue = run("plan.py", "status", "--dir", project)
            self.assertIn("已超过软预算", overdue.stdout)
            self.assertEqual(overdue.returncode, 0)
            invalid = run("plan.py", "start", "--dir", project, "--force", "--budget-minutes", "0")
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn("必须大于 0", invalid.stdout + invalid.stderr)


class InspectTemplateTests(unittest.TestCase):
    def test_inspect_outputs_master_layout_theme(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            template = root / "brand.pptx"
            make_pptx(template, pages=1)
            out = root / "audit.md"
            result = run("inspect_template.py", "--template", template, "--out", out)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(out.is_file())
            text = out.read_text(encoding="utf-8")
            self.assertIn("Slide size", text)
            self.assertIn("Layouts", text)
            self.assertIn("主题（Theme）", text)
            self.assertIn("第 1 页", text)


class VerifyTests(unittest.TestCase):
    def test_native_contract_passes_with_pptx_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            add_process_notes(project)
            write_meta(project, track="native", deliverables=["pptx"])
            make_pptx(project / "deck.pptx", pages=2)
            result = run("verify.py", "--project", project)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("RESULT: PASS", result.stdout)
            self.assertIn("PPTX 页数 = 2", result.stdout)
            self.assertIn("README.md 为内部工作版", result.stdout)
            # 页数边界只在显式设置时生效
            limited = run("verify.py", "--project", project, "--max-pages", "1")
            self.assertNotEqual(limited.returncode, 0)
            self.assertIn("<= 最多 1", limited.stdout)

    def test_native_missing_deliverable_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            write_meta(project, track="native", deliverables=["pptx"])
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("FAIL 交付 pptx：存在 deck.pptx", result.stdout)
            self.assertIn("RESULT: FAIL", result.stdout)

    def test_native_manifest_license_failure_is_not_hidden(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            write_meta(project, track="native", deliverables=["pptx"])
            make_pptx(project / "deck.pptx")
            (project / "assets").mkdir()
            (project / "assets/manifest.json").write_text(
                json.dumps({"images": [{"file": "missing.jpg", "license": "", "source_url": "", "author": ""}]}),
                encoding="utf-8",
            )
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("manifest", result.stdout)
            self.assertIn("RESULT: FAIL", result.stdout)

    def test_html_contract_pptx_only_checks_qa_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_html_project(project, pages=2)
            result = run("verify.py", "--project", project)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("CONTRACT track=html deliverables=pptx", result.stdout)
            self.assertIn("PPTX 页数 2 == HTML 数 2", result.stdout)
            self.assertIn("layout-report P0 为 0", result.stdout)
            # PPTX is the only requested deliverable; missing PDF/HTML/index must not fail.
            self.assertNotIn("FAIL", result.stdout)
            self.assertNotIn("交付 pdf", result.stdout)
            self.assertNotIn("交付 html", result.stdout)

    def test_html_contract_pptx_and_pdf_pages_must_match(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_html_project(project, pages=2)
            write_meta(project, track="html", deliverables=["pptx", "pdf"], slug="deck")
            make_pdf(project / "deck.pdf", pages=2)
            ok = run("verify.py", "--project", project)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("PDF 页数 2 == HTML 数 2", ok.stdout)
            make_pdf(project / "deck.pdf", pages=1)
            bad = run("verify.py", "--project", project)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("PDF 页数 1 == HTML 数 2", bad.stdout)
            self.assertIn("RESULT: FAIL", bad.stdout)

    def test_html_missing_final_shot_or_p0_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_html_project(project, pages=2)
            (project / "final-shots/02-test.png").unlink()
            missing_shot = run("verify.py", "--project", project)
            self.assertNotEqual(missing_shot.returncode, 0)
            self.assertIn("HTML 数 2 == final-shots PNG 数 1", missing_shot.stdout)
            make_html_project(project, pages=2)
            report = project / ".tmp-qa/layout-report.json"
            report.write_text(json.dumps({"pages": [{"p0": 0}, {"p0": 2}]}), encoding="utf-8")
            p0 = run("verify.py", "--project", project)
            self.assertNotEqual(p0.returncode, 0)
            self.assertIn("layout-report P0 为 0（实际 2）", p0.stdout)

    def test_html_external_image_fails_self_contained_check(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_html_project(project, pages=1)
            html = project / "slides/01-test.html"
            html.write_text(
                html.read_text(encoding="utf-8").replace(
                    "../assets/img/pixel.png", "https://example.invalid/remote.png"
                ),
                encoding="utf-8",
            )
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("HTML 无外部图片/字体依赖（发现 1 个）", result.stdout)
            self.assertIn("RESULT: FAIL", result.stdout)

    def test_legacy_slides_json_without_meta_is_inferred(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_html_project(project, pages=1)
            (project / "slides.json").write_text(
                json.dumps({"title": "旧项目", "slug": "deck", "slides": [{"file": "01-test.html"}]}, ensure_ascii=False),
                encoding="utf-8",
            )
            result = run("verify.py", "--project", project)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("track=html deliverables=pptx slug=deck", result.stdout)

    def test_workspace_smoke_deck_compatibility(self) -> None:
        smoke = SKILL.parents[2] / "smoke-deck"
        if not (smoke / "slides.json").is_file():
            self.skipTest("workspace smoke-deck fixture not present")
        result = run("verify.py", "--project", smoke)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("RESULT: PASS", result.stdout)


class V22ContractTests(unittest.TestCase):
    def test_v22_html_track_checks_pptx_terms_and_rejects_embedded(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "terms"
            make_html_project(project, pages=2)
            make_text_pptx(project / "deck.pptx", 2, text="HTML 导出里残留 V1")
            write_meta(
                project,
                track="html", deliverables=["pptx"], workflow_version="2.2",
                page_budget={"target": 2, "source": "user", "overage_approved": False, "overage_reason": ""},
                banned_terms=["V1"],
                media_policy={"required": False, "fallback_approved": False, "fallback_reason": "", "items": []},
                subagent_plan={
                    "needed": True, "reason": "测试",
                    "agents": [{"name": "r", "role": "独立评审", "independent": True}],
                    "independent_review": True, "independent_review_reason": "",
                },
            )
            write_qa(project)
            terms = run("verify.py", "--project", project)
            self.assertNotEqual(terms.returncode, 0)
            self.assertIn("禁用词为零", terms.stdout)
            self.assertIn("V1", terms.stdout)

            project2 = Path(td) / "embedded"
            make_html_project(project2, pages=2)
            write_meta(
                project2,
                track="html", deliverables=["pptx"], workflow_version="2.2",
                page_budget={"target": 2, "source": "user", "overage_approved": False, "overage_reason": ""},
                banned_terms=[],
                media_policy={"required": True, "fallback_approved": False, "fallback_reason": "",
                              "items": [{"kind": "video", "source": "v.mp4", "slides": [1],
                                         "status": "embedded"}]},
                subagent_plan={
                    "needed": True, "reason": "测试",
                    "agents": [{"name": "r", "role": "独立评审", "independent": True}],
                    "independent_review": True, "independent_review_reason": "",
                },
            )
            write_qa(project2)
            embedded = run("verify.py", "--project", project2)
            self.assertNotEqual(embedded.returncode, 0)
            self.assertIn("HTML 图版路径不能嵌入", embedded.stdout)

    def test_v22_complete_project_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(project)
            result = run("verify.py", "--project", project)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("RESULT: PASS", result.stdout)
            self.assertIn("未配置禁用词", result.stdout)
            self.assertIn("QA 签核 SHA256 与主交付件一致", result.stdout)

    def test_v22_banned_terms_fail_on_slide_and_notes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(project, text="Test slide V1 不该出现")
            write_meta(
                project,
                workflow_version="2.2",
                page_budget={"target": 2, "source": "user", "overage_approved": False, "overage_reason": ""},
                banned_terms=["V1"],
                media_policy={"required": False, "fallback_approved": False, "fallback_reason": "", "items": []},
                subagent_plan={
                    "needed": True, "reason": "测试",
                    "agents": [{"name": "r", "role": "独立评审", "independent": True}],
                    "independent_review": True, "independent_review_reason": "",
                },
            )
            write_qa(project)
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("禁用词为零", result.stdout)
            self.assertIn("V1", result.stdout)

    def test_v22_page_budget_overage_fails_when_user_given(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(
                project, pages=5,
                page_budget={"target": 4, "source": "user", "overage_approved": False, "overage_reason": ""},
            )
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("页数预算：5 页 > 目标 4 页", result.stdout)

    def test_v22_missing_subagent_review_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(
                project,
                subagent_plan={"needed": True, "reason": "测试", "agents": [],
                               "independent_review": False, "independent_review_reason": ""},
            )
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("needed=true 但 agents 为空", result.stdout)

    def test_v22_media_policy_rejects_fake_embedded_and_unapproved_poster(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(
                project,
                media_policy={"required": True, "fallback_approved": False, "fallback_reason": "",
                              "items": [{"kind": "video", "source": "v.mp4", "slides": [1],
                                         "status": "embedded"}]},
            )
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("未发现视频/音频对象", result.stdout)

            project2 = project / "poster"
            make_v22_project(
                project2,
                media_policy={"required": True, "fallback_approved": False, "fallback_reason": "",
                              "items": [{"kind": "video", "source": "v.mp4", "slides": [1],
                                         "status": "poster_only"}]},
            )
            poster = run("verify.py", "--project", project2)
            self.assertNotEqual(poster.returncode, 0)
            self.assertIn("poster_only", poster.stdout)

    def test_v22_embedded_movie_passes_and_hash_tamper_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(
                project, movie=True,
                media_policy={"required": True, "fallback_approved": False, "fallback_reason": "",
                              "items": [{"kind": "video", "source": "tiny.mp4", "slides": [1],
                                         "status": "embedded"}]},
            )
            ok = run("verify.py", "--project", project)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("找到 1 个媒体对象", ok.stdout)

            make_text_pptx(project / "deck.pptx", 2, text="Test slide changed")
            bad = run("verify.py", "--project", project)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("QA 签核 SHA256 与主交付件一致", bad.stdout)

    def test_v22_version_gate_requires_explicit_legacy(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(project)
            meta_path = project / "slides.json"
            data = json.loads(meta_path.read_text(encoding="utf-8"))
            data["meta"]["workflow_version"] = "2.1"
            meta_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            strict = run("verify.py", "--project", project)
            self.assertNotEqual(strict.returncode, 0)
            self.assertIn("低于 2.2", strict.stdout)
            legacy = run("verify.py", "--project", project, "--legacy")
            self.assertEqual(legacy.returncode, 0, legacy.stdout + legacy.stderr)
            self.assertIn("--legacy", legacy.stdout)

    def test_v22_subagent_threshold_and_independent_required(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "eight"
            make_v22_project(
                project, pages=8,
                subagent_plan={"needed": False, "reason": "只有 8 页不用评审", "agents": [],
                               "independent_review": False, "independent_review_reason": ""},
            )
            result = run("verify.py", "--project", project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("needed 不能为 false", result.stdout)

            project2 = Path(td) / "skip-review"
            make_v22_project(
                project2,
                subagent_plan={
                    "needed": True, "reason": "测试",
                    "agents": [{"name": "r", "role": "独立评审", "independent": True}],
                    "independent_review": False, "independent_review_reason": "没空评审",
                },
            )
            skip = run("verify.py", "--project", project2)
            self.assertNotEqual(skip.returncode, 0)
            self.assertIn("independent_review=false", skip.stdout)

    def test_v22_media_static_rejected_and_labels_must_appear(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td) / "static"
            make_v22_project(
                project,
                media_policy={"required": True, "fallback_approved": False, "fallback_reason": "",
                              "items": [{"kind": "video", "source": "v.mp4", "slides": [1],
                                         "status": "static"}]},
            )
            static = run("verify.py", "--project", project)
            self.assertNotEqual(static.returncode, 0)
            self.assertIn("必需媒体不能以 static 结项", static.stdout)

            project2 = Path(td) / "label"
            make_v22_project(
                project2, text="第 1 页没有标注",
                media_policy={"required": True, "fallback_approved": True, "fallback_reason": "用户同意",
                              "items": [{"kind": "video", "source": "v.mp4", "slides": [1],
                                         "status": "placeholder", "label": "待插入视频"}]},
            )
            missing = run("verify.py", "--project", project2)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("未出现标注「待插入视频」", missing.stdout)

            unapproved = Path(td) / "unapproved"
            make_v22_project(
                unapproved, text="第 1 页 待插入视频",
                media_policy={"required": True, "fallback_approved": False, "fallback_reason": "",
                              "items": [{"kind": "video", "source": "v.mp4", "slides": [1],
                                         "status": "placeholder", "label": "待插入视频"}]},
            )
            denied = run("verify.py", "--project", unapproved)
            self.assertNotEqual(denied.returncode, 0)
            self.assertIn("未获用户同意", denied.stdout)

            make_v22_project(
                project2, text="第 1 页 待插入视频",
                media_policy={"required": True, "fallback_approved": True, "fallback_reason": "用户同意",
                              "items": [{"kind": "video", "source": "v.mp4", "slides": [1],
                                         "status": "placeholder", "label": "待插入视频"}]},
            )
            ok = run("verify.py", "--project", project2)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("placeholder 标注已出现在", ok.stdout)

    def test_v22_typography_override_needs_reason(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(project)
            meta_path = project / "slides.json"
            data = json.loads(meta_path.read_text(encoding="utf-8"))
            data["meta"]["typography"] = {
                "body_pt": 18, "emphasis_pt": 22,
                "source": "template", "override_reason": "",
            }
            meta_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            bad = run("verify.py", "--project", project)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("override_reason 为空", bad.stdout)

            data["meta"]["typography"]["override_reason"] = "模板强制大字号"
            meta_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            ok = run("verify.py", "--project", project)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("字号基线：正文 18pt / 强调 22pt", ok.stdout)

    def test_v22_qa_independent_reviewer_must_be_named(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(project)
            qa_path = project / "qa" / "review.md"
            qa_text = qa_path.read_text(encoding="utf-8")
            qa_path.write_text(
                "\n".join(line for line in qa_text.splitlines() if not line.startswith("- 独立评审人：")) + "\n",
                encoding="utf-8",
            )
            bad = run("verify.py", "--project", project)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("缺“独立评审人”", bad.stdout)

    def test_audit_deck_reports_media_terms_and_font_sizes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = Path(td)
            make_v22_project(project, text="V1 media check", movie=True, banned=["V1"])
            result = run("audit_deck.py", "--project", project, "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["slides"], 2)
            self.assertGreaterEqual(report["media"], 1)
            self.assertTrue(any("V1" in hit for hit in report["banned_hits"]))
            self.assertTrue(report["font_histogram"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
