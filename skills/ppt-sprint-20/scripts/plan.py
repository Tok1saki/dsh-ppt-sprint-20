#!/usr/bin/env python3
"""可选的阶段与软时间预算记录；不设 20 分钟硬截止。"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

STATE_NAME = ".ppt-state.json"
STAGES = [
    ("brief", "目标与简报"),
    ("evidence", "证据与素材"),
    ("storyline", "故事线"),
    ("design", "设计"),
    ("production", "制作"),
    ("review", "验收"),
    ("delivery", "交付"),
]
STAGE_IDS = [stage for stage, _ in STAGES]


def now() -> datetime:
    return datetime.now().astimezone()


def fmt_duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}小时{minutes}分{secs}秒"
    if minutes:
        return f"{minutes}分{secs}秒"
    return f"{secs}秒"


def elapsed_seconds(state: dict) -> float:
    started = datetime.fromisoformat(state["started_at"])
    finished = state.get("finished_at")
    end = datetime.fromisoformat(finished) if finished else now()
    return (end - started).total_seconds()


def load_state(project: Path) -> dict:
    path = project / STATE_NAME
    if not path.is_file():
        raise SystemExit(f"未找到阶段记录：{path}（先运行 plan.py start --dir {project}）")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"无法读取阶段记录：{exc}")


def save_state(project: Path, state: dict) -> None:
    (project / STATE_NAME).write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def budget_lines(state: dict) -> list[str]:
    elapsed = elapsed_seconds(state)
    budget = state.get("budget_minutes")
    if budget is None:
        return [
            f"已用：{fmt_duration(elapsed)}",
            "时间预算：未设置（按任务难度自适应；没有内置硬时限）。",
        ]
    used = elapsed / 60
    remaining = float(budget) - used
    lines = [
        f"已用：{fmt_duration(elapsed)}；软预算：{budget:g} 分钟；剩余：{max(0.0, remaining):.1f} 分钟",
        "预算只作软约束：到点先保完整交付、事实与验收，删低优先级范围，不交半成品。",
    ]
    if remaining < 0:
        lines.append("已超过软预算：先做完整性与 P0 验收，明确记录删去的范围与未完成项。")
    elif budget:
        lines.append("提醒：为最终的完整渲染与验收预留时间。")
    return lines


def print_status(project: Path, state: dict) -> None:
    print(f"项目：{project}")
    print(f"开始：{state['started_at']}")
    for line in budget_lines(state):
        print(line)
    print("阶段：")
    current = state.get("current_stage", "brief")
    for stage, label in STAGES:
        if stage in state.get("done", []):
            mark = "[x]"
        elif stage == current:
            mark = "[>]"
        else:
            mark = "[ ]"
        print(f"  {mark} {label} ({stage})")
    checkpoints = state.get("checkpoints", [])
    if checkpoints:
        print("最近记录：")
        for item in checkpoints[-5:]:
            note = f" — {item['note']}" if item.get("note") else ""
            print(f"  {item['at']}  {item['stage']}{note}")
    if state.get("finished_at"):
        print(f"完成：{state['finished_at']}")


def command_start(args: argparse.Namespace) -> None:
    project = Path(args.dir).expanduser().resolve()
    if not project.exists():
        raise SystemExit(f"项目目录不存在：{project}（先运行 scaffold.py）")
    if args.budget_minutes is not None and args.budget_minutes <= 0:
        raise SystemExit("--budget-minutes 必须大于 0；未给截止时间就不要设置预算")
    state_path = project / STATE_NAME
    if state_path.exists() and not args.force:
        raise SystemExit(f"已存在阶段记录：{state_path}；查看用 status，重新开始加 --force")
    stamp = now().isoformat(timespec="seconds")
    state = {
        "version": 1,
        "project": str(project),
        "started_at": stamp,
        "budget_minutes": args.budget_minutes,
        "current_stage": "brief",
        "done": [],
        "checkpoints": [{"stage": "brief", "at": stamp, "note": "项目开始"}],
        "finished_at": None,
    }
    if args.force and state_path.exists():
        old_backup = project / (STATE_NAME + ".bak")
        old_backup.write_text(state_path.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"已备份旧阶段记录到：{old_backup}")
    save_state(project, state)
    print_status(project, state)


def command_status(args: argparse.Namespace) -> None:
    project = Path(args.dir).expanduser().resolve()
    print_status(project, load_state(project))


def command_checkpoint(args: argparse.Namespace) -> None:
    project = Path(args.dir).expanduser().resolve()
    state = load_state(project)
    if state.get("finished_at"):
        raise SystemExit("项目已结束（finished_at 已设置）；如需重开，使用 start --force")
    stage = args.stage
    index = STAGE_IDS.index(stage)
    stamp = now().isoformat(timespec="seconds")
    for done_stage in STAGE_IDS[:index]:
        if done_stage not in state["done"]:
            state["done"].append(done_stage)
    state["current_stage"] = stage
    state["checkpoints"].append({"stage": stage, "at": stamp, "note": args.note or ""})
    save_state(project, state)
    print_status(project, state)


def command_finish(args: argparse.Namespace) -> None:
    project = Path(args.dir).expanduser().resolve()
    state = load_state(project)
    if not state.get("finished_at"):
        stamp = now().isoformat(timespec="seconds")
        state["finished_at"] = stamp
        state["done"] = STAGE_IDS.copy()
        state["current_stage"] = "delivery"
        state["checkpoints"].append({"stage": "delivery", "at": stamp, "note": args.note or "完成"})
        save_state(project, state)
    print_status(project, state)
    if args.report is not None or args.write_report:
        report_path = Path(args.report).expanduser().resolve() if args.report else project / "production-log.md"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# 制作记录",
            "",
            f"- 项目：{project}",
            f"- 开始：{state['started_at']}",
            f"- 完成：{state['finished_at']}",
            f"- 用时：{fmt_duration(elapsed_seconds(state))}",
            "- 时间预算：" + (f"{state['budget_minutes']:g} 分钟（软）" if state.get("budget_minutes") is not None else "未设置"),
            "- 说明：预算不改变质量与交付契约；超时只用于调整范围，不用于伪造完成度。",
            "",
            "## 阶段与记录",
        ]
        for item in state.get("checkpoints", []):
            note = f"：{item['note']}" if item.get("note") else ""
            lines.append(f"- {item['at']} — {item['stage']}{note}")
        lines.extend(["", "## 交付前核对", "- [ ] 用户要求的交付格式齐备", "- [ ] `verify.py` 通过或未通过项已如实记录", "- [ ] 未验证项、降级与删减范围已写明"])
        report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"已写入制作记录：{report_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="阶段记录与可选软时间预算（不设硬截止）")
    sub = parser.add_subparsers(dest="command", required=True)

    start = sub.add_parser("start", help="开始或重新开始阶段记录")
    start.add_argument("--dir", default=".", help="项目目录")
    start.add_argument("--budget-minutes", type=float, default=None,
                       help="可选软预算（仅在用户给出截止时间时设置）")
    start.add_argument("--force", action="store_true", help="已有记录时备份并重新开始")
    start.set_defaults(func=command_start)

    status = sub.add_parser("status", help="查看当前阶段与用时")
    status.add_argument("--dir", default=".", help="项目目录")
    status.set_defaults(func=command_status)

    checkpoint = sub.add_parser("checkpoint", help="记录阶段进展")
    checkpoint.add_argument("stage", choices=STAGE_IDS)
    checkpoint.add_argument("--dir", default=".", help="项目目录")
    checkpoint.add_argument("--note", default="", help="可选说明")
    checkpoint.set_defaults(func=command_checkpoint)

    finish = sub.add_parser("finish", help="结束记录并可选生成 production-log.md")
    finish.add_argument("--dir", default=".", help="项目目录")
    finish.add_argument("--note", default="", help="结束说明")
    finish.add_argument("--write-report", action="store_true", help="写入默认 production-log.md")
    finish.add_argument("--report", default=None, help="把制作记录写到指定文件")
    finish.set_defaults(func=command_finish)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
