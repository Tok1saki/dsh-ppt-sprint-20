# Changelog

## 2.0.0 — 2026-12-28

### Changed
- **质量优先、时间自适应**：去掉默认 20 分钟硬倒计时与 `timebox.py`；改由 `plan.py` 记录阶段，只有用户给出截止时间时才设软预算。技能名与入口继续沿用 `ppt-sprint-20`，文档明确“20 不是时限”。
- **默认交付改为用户要求的格式**：`scaffold.py` 默认只设 `pptx`；PDF / HTML / README 只有用户明确要求或交付契约包含时才作为交付物验收。最终回复也不再默认推四件套。
- **两条明确制作路径**：新增 `track=native`（套模板 / 原生可编辑）与 `track=html`（从零设计，图版 PPTX）；`scaffold.py` 根据路径生成对应目录和文档模板。
- **可配置验收**：`verify.py` 读取 `slides.json` 的 `track` / `deliverables` / `slug`，只硬性检查交付契约，并校验 HTML 路径的截图、布局报告、自包含资源和交付格式页数一致；保留对旧 `slides.json` 项目的默认推断。
- **子 agent 规则明确化**：启动前告知数量与分工；给出适合/不适合委派清单、合同字段、合并和验收责任。
- **文档重构**：`SKILL.md` 精简为触发 / 硬规则 / 流程 / 工具入口；详细操作、模板原生路径、子 agent 合同、视觉方向、质量清单、失败与缩范围分别放入 `references/`。
- **模板与记录**：新增 `outline.md`、`sources.md`、`design-record.md` 项目模板；README 区分内部工作版与交付物；项目状态和阶段记录改由 `brief.md` / `plan.py` 承载。

### Added
- `scripts/inspect_template.py`：解析 PPTX 尺寸、版式、占位符、示例页、主题字体与配色。
- `tests/test_tools.py`：结构 / 脚手架 / 阶段记录 / 模板审计 / 交付契约测试（含只交 PPTX、HTML 路径与旧项目兼容）。
- 技能自己的 `README.md`、`LICENSE` 与 `CHANGELOG.md`。

### Removed
- `scripts/timebox.py`（硬 20 分钟计时、固定阶段时长）。
- `references/20min-runbook.md`、`direction-briefs.md`、`qa-checklist.md`、`degradation.md`、`retrospective.md`（内容按质量优先原则重写或合并）。
- 脚手架中的 `direction-approved.md` 硬性 A/B/C 记录要求（改为 `design-record.md`；无模板新设计默认给方向样张，已授权直接做时可记录理由后推进）。

### Fixed
- 旧 `timebox.py` 先写入 `current_stage` 再读取原状态导致阶段记录错误的问题（随重构移除）。
- 旧脚手架即使只要 PPTX 也强制生成四件套路径的问题。

### Compatibility
- Skill 目录名、`/ppt-sprint-20` 入口与原自动触发词保留；`disable-model-invocation` 仍为 `false`，如需纯显式入口请在安装副本中改为 `true`。
- 旧项目可继续使用 `verify.py`（无新 meta 时按 HTML 路径与 `pptx` 默认契约推断）；旧项目若要从“四件套”迁移，在 `slides.json` 中补 `meta` 字段或运行 `verify.py --deliverables ...` 覆盖。
