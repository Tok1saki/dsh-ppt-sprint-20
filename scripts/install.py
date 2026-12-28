#!/usr/bin/env python3
"""Install ppt-sprint-20 from this bundle repository on Linux or Windows.

Uses only the Python standard library. The source repository is validated first;
the skill is staged and validated before replacing an existing installation. The
previous installation is moved to a timestamped backup outside the skills root.
Personal data under ~/.dsh/ppt-sprint-20/ is never touched.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_NAMES = ("ppt-sprint-20",)
IGNORE_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".DS_Store",
    ".git",
    ".github",
    "tests",
    ".venv",
    "venv",
    "node_modules",
}


def fail(message: str) -> "NoReturn":
    print(f"错误: {message}", file=sys.stderr)
    raise SystemExit(2)


def ignore_runtime(directory: str, names: list[str]) -> set[str]:
    return {name for name in names if name in IGNORE_NAMES or name.endswith((".pyc", ".pyo"))}


def validator_path(repo_root: Path) -> Path:
    path = repo_root / "scripts" / "validate_skill.py"
    if not path.is_file():
        fail(f"缺少校验脚本: {path}")
    return path


def run_validator(repo_root: Path, target: Path, full: bool) -> None:
    args = [sys.executable, str(validator_path(repo_root)), "--root", str(target)]
    if full:
        args.extend(["--standard-repo", "--portable"])
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        fail(f"校验失败:\n{detail}")


def main() -> int:
    parser = argparse.ArgumentParser(description="安装 ppt-sprint-20 到 DSH 技能目录（Linux/Windows 通用）。")
    parser.add_argument("--target-root", help="技能根目录（默认: DSH_SKILLS_DIR 或 ~/.dsh/skills）")
    parser.add_argument("--install-deps", action="store_true", help="安装 requirements.txt 中的 Python 依赖（默认不自动安装）")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    for name in SKILL_NAMES:
        skill_dir = repo_root / "skills" / name
        for required in ("SKILL.md", "README.md", "LICENSE"):
            if not (skill_dir / required).is_file():
                fail(f"仓库缺少 skills/{name}/{required}")

    run_validator(repo_root, repo_root, full=True)

    target_root = Path(args.target_root or os.environ.get("DSH_SKILLS_DIR") or (Path.home() / ".dsh" / "skills"))
    target_root = target_root.expanduser().resolve()
    target_root.mkdir(parents=True, exist_ok=True)
    backup_root = Path(os.environ.get("DSH_SKILL_BACKUPS_DIR") or (target_root.parent / ".skill-backups")).expanduser().resolve()

    for name in SKILL_NAMES:
        source_skill = repo_root / "skills" / name
        target = target_root / name
        stage = Path(tempfile.mkdtemp(prefix=f".{name}-stage.", dir=str(target_root)))
        stage_skill = stage / name
        try:
            shutil.copytree(source_skill, stage_skill, ignore=ignore_runtime)
            run_validator(repo_root, stage_skill, full=False)
            if args.install_deps:
                deps = subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(repo_root / "requirements.txt")])
                if deps.returncode != 0:
                    fail("依赖安装失败；现有安装未改动，可修复环境后重试")

            if target.exists() or target.is_symlink():
                backup_root.mkdir(parents=True, exist_ok=True)
                stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                backup = backup_root / f"{name}.backup.{stamp}"
                counter = 1
                while backup.exists() or backup.is_symlink():
                    backup = backup_root / f"{name}.backup.{stamp}-{counter}"
                    counter += 1
                shutil.move(str(target), str(backup))
                print(f"已备份现有技能目录: {backup}")
            stage_skill.replace(target)
        except BaseException:
            shutil.rmtree(stage, ignore_errors=True)
            raise
        finally:
            shutil.rmtree(stage, ignore_errors=True)

        print(f"安装完成: {target}")
        print("在 DSH 中通过 /ppt-sprint-20 或原有触发词调用。个人数据目录 ~/.dsh/ppt-sprint-20/ 未被修改。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
