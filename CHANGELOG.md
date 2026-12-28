# 变更记录

本文件记录 `dsh-ppt-sprint-20` 仓库（技能包 + 技能本体）的用户可见改动。

## [2.0.0] - 2026-12-28

### 新增

- 仓库级标准交付：跨平台 Python 安装器、结构/可移植性校验器、仓库测试、平台说明、贡献指南、PR 模板、固定依赖与 Linux/Windows CI。
- `scripts/install.py`：先校验，再经暂存目录安装 `skills/ppt-sprint-20` 到技能根目录；重复安装带时间戳备份；不修改个人数据目录；可选 `--install-deps`。
- `scripts/validate_skill.py`：独立校验技能包、单技能仓库与 `skills/*/` 多技能仓库；支持 `--standard-repo --portable`。
- `requirements.txt`：固定 `python-pptx`、`pypdf`、`Pillow` 版本，供工具脚本与测试安装。
- `docs/PLATFORMS.md`、`docs/CONTRIBUTING.md` 与 GitHub Actions 双平台（Ubuntu/Windows）× Python 3.10/3.12 CI。

### 变更

- README 安装与验证改为 Python 入口，不再依赖 POSIX 符号链接或 Bash；保留 DSH 技能包说明。
- 仓库根目录不再要求改写技能布局：技能位于 `skills/ppt-sprint-20`，标准仓库校验按技能包仓库处理。
- 根 `package.json` 保持为技能包元数据，补充验证与测试脚本入口。
- 校验器在 Windows 非 UTF-8 控制台输出中文时使用可替换字符，避免 `UnicodeEncodeError`；CI 工作流设置 `PYTHONUTF8=1`。

### 验证

- 2026-12-28 GitHub Actions `validate`（run 52215829613，commit `55bf074`）在 `ubuntu-latest` / `windows-latest` × Python 3.10 / 3.12 的 4 个矩阵任务全部通过。

### 技能本体（v2.0.0）

- `ppt-sprint-20` 改为质量优先、时间自适应；不改技能名与原有触发词。默认只交付用户要求的格式（默认 `.pptx`），不再默认四件套，不再内置 20 分钟硬时限。
- 支持 `native`（套模板、原生可编辑）与 `html`（HTML 渲染、图版 PPTX）两条路径；子 agent 按数量与分工启动；含模板审计、软预算与交付契约校验。
- 详见 `skills/ppt-sprint-20/CHANGELOG.md`。

## [1.0.0]

- 初始技能包：`ppt-sprint-20` 的调研、素材、方向、写作、渲染与验收流程；具体历史见技能内 CHANGELOG。
