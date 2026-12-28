#!/usr/bin/env python3
"""Standard-library-only tests for the ppt-sprint-20 bundle repository."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
SKILL = ROOT / "skills" / "ppt-sprint-20"


def run(args: list[object], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, *[str(a) for a in args]],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
    )


class RepositoryTests(unittest.TestCase):
    def test_repository_validates_as_portable_bundle(self) -> None:
        result = run(["scripts/validate_skill.py", "--root", ".", "--standard-repo", "--portable"])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn("多技能", result.stdout)
        self.assertIn("ppt-sprint-20", result.stdout)

    def test_installer_installs_skill_and_reinstall_backs_up(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_root = Path(tmp) / "skills"
            result = run(["scripts/install.py", "--target-root", skills_root])
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            installed = skills_root / "ppt-sprint-20"
            self.assertTrue((installed / "SKILL.md").is_file())
            self.assertTrue((installed / "scripts" / "plan.py").is_file())
            self.assertTrue((installed / "templates" / "base.css").is_file())
            self.assertFalse((installed / "tests").exists())
            self.assertEqual(list(skills_root.glob(".ppt-sprint-20-stage.*")), [])

            result = run(["scripts/install.py", "--target-root", skills_root])
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            backups = list((Path(tmp) / ".skill-backups").glob("ppt-sprint-20.backup.*"))
            self.assertEqual(len(backups), 1)
            self.assertTrue((backups[0] / "SKILL.md").is_file())
            self.assertTrue((installed / "SKILL.md").is_file())

    def test_installer_does_not_touch_personal_data_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            personal = home / ".dsh" / "ppt-sprint-20"
            personal.mkdir(parents=True)
            profile = personal / "profile.md"
            profile.write_text("private", encoding="utf-8")
            env = os.environ.copy()
            env["HOME"] = str(home)
            env["USERPROFILE"] = str(home)
            env.pop("DSH_SKILLS_DIR", None)
            result = run(["scripts/install.py"], env=env)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue((home / ".dsh" / "skills" / "ppt-sprint-20" / "SKILL.md").is_file())
            self.assertEqual(profile.read_text(encoding="utf-8"), "private")

    def test_workflow_covers_linux_windows_and_tool_tests(self) -> None:
        workflow = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn("ubuntu-latest", workflow)
        self.assertIn("windows-latest", workflow)
        self.assertIn("validate_skill.py --root . --standard-repo --portable", workflow)
        self.assertIn("unittest discover -s tests", workflow)
        self.assertIn("skills/ppt-sprint-20/tests", workflow)


if __name__ == "__main__":
    unittest.main()
