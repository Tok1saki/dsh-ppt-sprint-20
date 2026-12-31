# Changelog

## 2.2.0 — 2026-12-31

### Added
- **审美基线**：`references/design-baseline.md` 给单焦点、三秒读、留白、节奏与反模式；**正文默认 16pt，18pt 只作结论/关键判断/关键数字的强调**，模板/用户指定时记录覆盖。
- **改版流程**：`references/revision-loop.md` + `templates/revision.md`；改字号、换风格、增删页、加视频、改关键数字都重走 brief/证据/渲染/QA/verify。
- **媒体规则**：`references/media-and-assets.md` 的 `embedded` / `placeholder` / `poster_only` / `static` 四态与 `media_policy`；海报帧不能冒充视频；`placeholder` / `poster_only` 均需 `fallback_approved` + 理由且页面出现 `label`；HTML 图版路径不支持嵌视频。
- **证据/术语规则**：`references/evidence-and-terms.md`；禁用词/版本号写入 `banned_terms`；事实、推断、待确认、重建命令分开标注。
- **独立评审门槛**：新稿 ≥8 页、大改、媒体、跨来源证据等至少 1 个独立子 agent + 1 次独立评审；`subagent_plan` 记录 `needed`、理由、参与者与独立评审人。
- **验收强门禁**：`verify.py` 检查禁用词（正文+备注）、页数预算、媒体对象、子 agent 记录、QA 结论/复核人/独立评审/SHA256、改版记录；`audit_deck.py` 输出媒体/计数/禁用词/字号分布/哈希状态。

### Changed
- `SKILL.md` 升至 2.2.0；description 与启动条件加入改字号、换风格、增删页、加视频/媒体、替换图片、改关键数字等改版触发。
- `scaffold.py` 写入 2.2 的 `meta` 字段，生成 `qa/review.md` 与 `templates/revision.md`，新增 `--banned-terms`。
- 2.2 严格项按 `workflow_version >= 2.2` opt-in；旧项目继续按旧契约验收。
- README、workflow、quality-checklist、template-native、subagent-contracts、failure-and-scope、brief/design-record 模板同步更新。

### Verification
- 2026-12-31：技能工具测试 28 项通过；仓库测试 4 项通过；结构校验通过。
- 边界：真实 PowerPoint 播放与 HTML 路径视频未验证；未把“add_movie 写入成功”当播放验证。

## 2.1.0 — 2026-12-28

### Added
- 与 `lab-ledger` 实验台账协作：优先读取证据包并以 `C-xxxx` / `R-xxxx` 引用；更新已有 PPT 前先对比基线、保留人工修改，按最小必要改动更新，并把结论 ID 写入演讲者备注。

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
