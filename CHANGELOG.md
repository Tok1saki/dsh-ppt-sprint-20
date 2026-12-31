# 变更记录

本文件记录 `dsh-ppt-sprint-20` 仓库（技能包 + 技能本体）的用户可见改动。

## [2.2.0] - 2026-12-31

### 新增

- **审美基线**：`references/design-baseline.md` 统一单焦点、三秒读、留白、节奏与反模式；正文默认 16pt，18pt 仅用于结论/关键判断/关键数字；模板/用户指定时记录覆盖，不以缩小字号硬塞，也不把整页铺成 18。
- **改版流程**：`references/revision-loop.md` 与 `templates/revision.md`；改字号、换风格、增删页、加视频、改关键数字都要求重读 skill、写 `revision.md`、重核证据、重渲染、重验收，不静默补丁。
- **媒体与素材规则**：`references/media-and-assets.md` 定义 `embedded` / `placeholder` / `poster_only` / `static` 四态；海报帧不能冒充视频；`placeholder` / `poster_only` 均需 `fallback_approved` + 理由且页面出现 `label`；HTML 图版路径不能嵌视频。
- **证据与术语规则**：`references/evidence-and-terms.md`；用户禁用词/版本号进入 `banned_terms`；区分原文事实、推断、待确认与重建命令。
- **验收门禁**：`verify.py` 检查禁用词、页数预算、媒体对象、子 agent 记录、QA 签核（含交付件 SHA256）与改版记录；`audit_deck.py` 审计媒体对象、禁用词、占位符、字号分布、备注与 QA 哈希。
- **独立评审**：`subagent-contracts.md` 给出触发门槛（新稿 ≥8 页、大改、媒体、跨来源证据等至少 1 个独立子 agent + 1 次独立评审）；`subagent_plan` 记录需要与否及理由，不用主 agent 自审冒充。
- `docs/case-study-20261231.md`：五个失效模式的真实案例复盘与规则落点。

### 变更

- `scaffold.py` 写入 `workflow_version: 2.2`、`page_budget`（区分用户预算/未设定）、`banned_terms`、`typography`、`media_policy`、`subagent_plan`；生成 `qa/review.md` 与 `revision.md`；新增 `--banned-terms`。
- `SKILL.md` 与 description 扩充改版触发词；硬规则、流程、QA、模板原生、失败降级同步 2.2 规则。
- 2.2 严格项只对 `workflow_version >= 2.2` 生效；旧项目按旧契约兼容，避免一上来全部失败。

### 验证

- 2026-12-31：`tests` 4 项与 `skills/ppt-sprint-20/tests` 28 项通过；`validate_skill.py --root . --standard-repo --portable` 通过（13 个脚本、自动触发、标准仓库/跨平台）。
- 已知边界：真实 PowerPoint 播放、HTML 路径视频嵌入未验证；案例中的旧 18pt 稿未重做，只用于说明规则落点。

### 技能本体（v2.2.0）

- 详见 `skills/ppt-sprint-20/CHANGELOG.md` 与 `docs/case-study-20261231.md`。

## [2.1.0] - 2026-12-28

### 新增

- 与 `lab-ledger` 实验台账协作：读取证据包并以 `C-xxxx` / `R-xxxx` 引用结论与运行；更新已有 PPT 前对比台账基线、保留人工改动，按最小必要改动更新，并把结论 ID 写入演讲者备注。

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
