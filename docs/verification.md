# 验证记录

- 日期：2026-12-28
- 仓库：`dsh-ppt-sprint-20`（技能位于 `skills/ppt-sprint-20`）
- 环境：Linux；Python 3.12.14；`python-pptx==1.0.2`、`pypdf==6.21.4`、`Pillow==12.3.0`；测试框架为标准库 `unittest`

## 已执行并通过

| 检查 | 命令 | 结果 |
|---|---|---|
| 标准仓库与可移植性校验 | `python scripts/validate_skill.py --root . --standard-repo --portable` | 通过；布局为技能仓库（多技能），技能数 1，名称 `ppt-sprint-20`，自动/未禁用触发，脚本数 12，标准仓库 是，跨平台基线 是，Shell 语法 checked |
| 仓库测试 | `python -m unittest discover -s tests -v` | 4 项全部通过 |
| 技能工具测试 | `python -m unittest discover -s skills/ppt-sprint-20/tests -v` | 15 项全部通过 |
| 隔离安装 / 重装 | `scripts/install.py --target-root <临时目录>`（由仓库测试覆盖） | 安装成功；重装生成带时间戳备份；暂存目录清理；不修改个人数据目录 |
| 旧项目兼容 | 对工作区 `smoke-deck` 运行 `verify.py` | 通过；推断为 html 路径、默认 pptx 交付契约，未强制四件套 |
| skill-forge 自身 | `python3 scripts/validate_skill.py --root . --standard-repo --portable`；`python3 -m unittest discover -s tests -q` | 通过；17 项测试通过 |
| 远端 CI | GitHub Actions `validate`，run `52215829613`（commit `55bf074`） | 4 个矩阵任务全部通过：Ubuntu/Windows × Python 3.10/3.12 |

## 覆盖范围

- 校验器：单技能与 `skills/*/` 多技能仓库；技能名与目录一致性；标准仓库文件；Linux/Windows 可移植性；`--portable` 在缺少 Bash 时返回 skipped 而非假通过。
- 安装器：源仓库校验、暂存安装、重复安装备份、个人数据隔离、Windows/Linux Python 通用入口。
- 技能脚手架：native 带模板与交付契约；html 默认只交 pptx；错误格式 / 非空目录防护。
- `plan.py`：无预算不设硬截止、有预算只设软预算、超预算提醒、阶段与完成记录。
- `inspect_template.py`：模板尺寸、版式、示例页、主题信息。
- `verify.py`：native 只交 pptx、缺交付物、页数边界、素材授权缺失；html 只交 pptx 时检查布局报告与截图；pptx+pdf 页数一致；截图 / P0 / 外链图片失败；旧 `slides.json` 推断兼容。
- 交付契约：默认只检查 `pptx`；其余格式只有明确要求才进入检查。

## 未验证 / 边界

- **Windows 桌面手动验证未执行**：本机是 Linux；Windows 原生执行由 GitHub Actions 的 `windows-latest` 矩阵（Python 3.10/3.12）完成，自动校验与全部测试通过，但未在真实 Windows 桌面手动操作交互流程。
- **远端 GitHub Actions**：2026-12-28 推送后已运行，4 个矩阵任务通过（run `52215829613`，commit `55bf074`）；之后改动以最新运行结果为准。
- **真实 Electron / Node HTML 渲染未重新执行**：本环境无 Node/Electron；旧 `render_batch.js`、`qa_layout.js` 保持原样，相关测试使用合成夹具，不等同于真实渲染端到端。
- **PowerPoint 人工打开未验证**：python-pptx 生成/检查不等同于在桌面 PowerPoint 中完整检查复杂动画、SmartArt、字体替换与打印效果。
- **模板原生制作全链路未重跑**：`inspect_template.py` 使用 python-pptx 最小模板与默认模板测试；实际品牌模板仍需在真实任务中审计后制作。
- 技能名及 `/ppt-sprint-20` 自动触发入口按兼容性保留；如改成纯显式调用，把技能 frontmatter 的 `disable-model-invocation` 改为 `true`。
