#!/usr/bin/env python3
"""离线工具测试：不调用 Electron、不访问网络，不修改真实交付项目。"""
from __future__ import annotations

import base64
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from pypdf import PdfWriter
from pptx import Presentation
from pptx.util import Inches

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
        "# 来源\n\n所有数字来自合成测试数据；图片为本地自造占位。授权：测试用。\n", encoding="utf-8"
    )
    (project / "README.md").write_text("# Internal working README\n\nNot a requested deliverable.\n", encoding="utf-8")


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
                         "slides.json", "notes.json", "template.pptx", "assets/manifest.json"):
                self.assertTrue((project / name).is_file(), name)
            self.assertFalse((project / "slides").exists())
            self.assertFalse((project / "final-shots").exists())
            meta = json.loads((project / "slides.json").read_text(encoding="utf-8"))["meta"]
            self.assertEqual(meta["slug"], "report")
            self.assertEqual(meta["track"], "native")
            self.assertEqual(meta["deliverables"], ["pptx", "readme"])
            self.assertEqual(meta["target_pages"], 6)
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
