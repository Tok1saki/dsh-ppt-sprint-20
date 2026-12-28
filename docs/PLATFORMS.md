# 支持平台与运行环境

## 声明

- **Linux**：支持，使用 Python 3.10+。核心校验与安装入口为 `python3 scripts/validate_skill.py` / `python3 scripts/install.py`；Bash 仅用于可选包装脚本。
- **Windows**：支持 Windows 10/11，使用 Python 3.10+。直接运行 `python scripts/validate_skill.py` / `python scripts/install.py`，不需要 Bash。
- **macOS、WSL 及其他平台**：未声明支持，未单独验证；Linux/Windows 兼容不等同于这些平台已实测。

## 依赖

- Python 3.10+；本仓库测试与校验器只用标准库。
- `skills/ppt-sprint-20/scripts/` 的 PowerPoint/PDF 处理依赖 `requirements.txt` 中固定版本：`python-pptx==1.0.2`、`pypdf==6.21.4`、`Pillow==12.3.0`。
- HTML 路径的 Electron 渲染器是可选能力；本仓库的 CI 不安装 Electron，不把它计入自动化通过项。
- LibreOffice / PowerPoint / ffmpeg 等外部工具如被具体任务使用，需由任务环境提供；缺失时相关渲染和抽检属于“未验证”，不能声称通过。

## 验证状态（2026-12-28）

- Linux（2026-12-28）：root `validate_skill.py --root . --standard-repo --portable` 通过；root 测试 4 项、`skills/ppt-sprint-20/tests` 工具测试 15 项全部通过，详见 `docs/verification.md`。
- Windows：2026-12-28 GitHub Actions `windows-latest` 原生执行校验与全部测试并通过（Python 3.10、3.12 两个矩阵任务）；本机 Linux 上未做 Windows 桌面手动验证。
- GitHub Actions：2026-12-28 `validate`（run 52215829613，commit `55bf074`）在 Ubuntu/Windows × Python 3.10/3.12 四个矩阵任务全部通过；之后改动以最新运行结果为准。
- Electron 实际渲染与真实 PowerPoint 打开：本轮未执行。

## 未验证项的处理

任务交付时必须说明哪些平台、外部工具和渲染步骤实际跑过；未运行的项记录为“未验证/待确认”，不要用本文件或 CI 配置的存在替代真实运行证据。
