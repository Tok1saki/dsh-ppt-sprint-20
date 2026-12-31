# 验证记录

## 2026-12-31（v2.2.0）

- 环境：Linux；Python 3.12.14；`python-pptx==1.0.2`、`pypdf==6.21.4`、`Pillow==12.3.0`；标准库 `unittest`。

| 检查 | 命令 | 结果 |
|---|---|---|
| 标准仓库与可移植性校验 | `python scripts/validate_skill.py --root . --standard-repo --portable` | 通过；技能 1 个，名称 `ppt-sprint-20`，自动/未禁用触发，脚本 13 个，标准仓库/跨平台基线 是 |
| 仓库测试 | `python -m unittest discover -s tests -v` | 4 项全部通过 |
| 技能工具测试 | `python -m unittest discover -s skills/ppt-sprint-20/tests -v` | 28 项全部通过（含 13 项 v2.2 契约测试） |

### v2.2 覆盖范围

- `verify.py`：v2.2 完整项目通过；禁用词命中正文或备注失败；用户页数预算超限或 `source=user` 无目标失败；声明需要子 agent 但无参与者、`needed=false` 绕过 ≥8 页/改版/必需媒体门槛、`independent_review=false` 绕过均失败；假 `embedded`、`required=true` 的 `static`、未批准或无页面标注的 `poster_only`、未批准或无理由或无页面标注的 `placeholder` 失败；`typography` 覆盖基线但无 `override_reason` 失败；独立评审人缺失失败；真实 `add_movie` 媒体对象通过；签核后修改交付件导致 SHA256 不一致失败；显式 `<2.2` 版本不加 `--legacy` 失败，未声明版本的旧项目不因缺少 v2.2 字段而失败。仅交付 HTML 时禁用词与 `placeholder` 标注也读取 HTML 文本。
- `audit_deck.py`：媒体/图片对象、禁用词、字号分布、未显式设字号的继承 run 数、备注与 QA 哈希状态；不再把“全篇无备注”当阻断项。
- `scaffold.py`：2.2 meta 字段、`qa/review.md` 与 `--banned-terms`。
- 文档：`design-baseline.md`、`revision-loop.md`、`media-and-assets.md`、`evidence-and-terms.md` 与 `docs/case-study-20261231.md` 已随仓库提供。

### 未验证 / 边界

- 真实 PowerPoint 播放未验证；`add_movie` 写入成功不等于目标机可播放，需要目标机试播。
- HTML 图版路径的 `export_pptx.py` 不能嵌入视频；技能拒绝 `embedded` 声明，只测了拒绝路径，未实现视频嵌入。
- 案例中的旧 18pt 稿没有重做；案例只证明规则与失效模式，不证明旧稿已修复。
- 16pt 字号分布由 `audit_deck.py` 报告并靠 QA 签核确认，未在 `verify.py` 中硬性要求每个正文 run 等于 16；原因是模板、标题、脚注、表格和长提示词存在合法例外，硬判会制造误报。
- `qa/review.md` 的 SHA256 只核对首个 hash / 主交付件；同时交付 PPTX+PDF 时，未逐个核验所有交付件哈希。
- `banned_terms` 为空列表表示“未配置禁用词”，规则不会反推项目是否应配置；需在 Brief/案例中明确版本号等禁用词。
- 未声明 `workflow_version` 的旧项目仍按旧契约兼容（不会因缺 2.2 字段失败）；显式声明 `<2.2` 的项目需 `--legacy` 才能按旧契约校验，这是为避免“写低版本绕过新门禁”的折中，不是完整的历史版本判定。

## 2026-12-28（v2.1.0）

- 日期：2026-12-28
- 仓库：`dsh-ppt-sprint-20`（技能位于 `skills/ppt-sprint-20`）
- 环境：Linux；Python 3.12.14；`python-pptx==1.0.2`、`pypdf==6.21.4`、`Pillow==12.3.0`；测试框架为标准库 `unittest`

## 已执行并通过

| 检查 | 命令 | 结果 |
|---|---|---|
| 标准仓库与可移植性校验 | `python scripts/validate_skill.py --root . --standard-repo --portable` | 通过；布局为技能仓库（多技能），技能数 1，名称 `ppt-sprint-20`，自动/未禁用触发，脚本数 12，标准仓库 是，跨平台基线 是，Shell 语法 checked |
| 仓库测试 | `python -m unittest discover -s tests -v` | 4 项全部通过 |
| 技能工具测试 | `python -m unittest discover -s skills/ppt-sprint-20/tests -v` | 15 项全部通过（当次版本；v2.2 已增至 28 项） |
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
