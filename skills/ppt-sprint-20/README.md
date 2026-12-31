# ppt-sprint-20｜PPT Create

`ppt-sprint-20` 是一个面向 DSH agent 的高质量 PPT 制作 / 重构技能。**“20”是沿用的名称，不是 20 分钟硬时限。** 它把流程从“先赶时间交四件套”改为“先对齐目标与证据，再按任务难度分配时间，最后按真实交付契约验收”。

显示名：**PPT Create**（使用说明和回复里可这样称呼）。调用入口仍为 `ppt-sprint-20`，并保留原有自动触发词。

## 这个版本解决什么问题

- **审美基线，不只靠感觉**：`references/design-baseline.md` 给出单焦点、三秒读、留白、节奏、反模式；**正文默认 16pt，18pt 只用于结论/关键判断/关键数字**，不把全篇铺成 18。模板/用户指定时记录覆盖，不靠缩字硬塞。
- **改版也是正式流程**：改字号、换风格、增删页、加视频、改关键数字，都必须重读 skill、写 `revision.md`、重核、重渲染、重验收；不能直接全稿替换或复用旧 QA。
- **媒体先探测**：视频/音频/交互/字体在 brief 里列清单；海报帧不能冒充视频；占位/静态替代需用户同意并写 `media_policy`。
- **只交用户要的**：默认交付只有 `.pptx`；PDF、HTML、README 只有用户明确要求或确实需要时才进入交付契约，不再默认“四件套”。
- **不限时也能做**：不内置 20 分钟倒计时；用户给了截止时间才用 `plan.py` 设软预算，到点优先保完整性、事实与验收，不交半成品。
- **两条制作路径**：
  - `native`：用户给模板，或要 PowerPoint 内可逐项编辑；使用模板母版 / 版式 / 字体，输出原生 PPTX。
  - `html`：从零设计，以 HTML 为设计母版，渲染 PDF / 截图后导出图版 PPTX；必须在 brief 阶段告知用户 PPTX 不是逐项可编辑。
- **按交付契约验收**：`verify.py` 只硬性检查用户要求的格式；配置 HTML 路径时另查截图、布局报告等 QA 证据。
- **子 agent 按门槛用**：新稿 ≥8 页、大改、媒体、跨来源证据等必须至少 1 个独立子 agent + 1 次独立评审；小改可不启动但要在 `subagent_plan` 写理由。启动前告知数量与分工，不得用主 agent 自审冒充。
- **验收看证据，不看文件存在**：2.2 项目检查禁用词、页数预算、媒体对象与页面标注、子 agent 门槛/独立评审、QA 签核（含交付件 SHA256）；签核后再改文件会失败。未声明版本的旧项目按旧契约兼容；显式旧版本需 `--legacy`。

## 与 lab-ledger 配合

项目已有 `ledger/` 实验台账时，先读 `ledger/reports/evidence-pack.md`，用 `C-xxxx` / `R-xxxx` 作为结论与运行引用。更新已交付的 PPT 时，先让 lab-ledger 做基线对比并列出人工改动；按最小必要改动更新、保留未涉及页面，并把相关 `C-xxxx` 写进演讲者备注。台账对比不替代 PPT 的渲染检查。

## 何时用 / 何时不用

用：用户要求制作、重做、改版、优化 PPT / 幻灯片 / 演示文稿，包括改字号、换风格、增删页、加视频/媒体、替换图片、改关键数字，或制作中途要重构视觉与叙事。

不用：普通问答、只查资料、只阅读某份 PPT 的第几页数据；这些情况直接回答即可。

支持自动触发（`disable-model-invocation: false`）。如需改成只能显式调用，将 `SKILL.md` 的该字段改为 `true` 并重新安装即可。

## 环境

- 必需：DSH（或能扫描本地 skill 目录的 agent 运行环境）。
- Python 工具：`scaffold.py`、`plan.py`、`verify.py`、`inspect_template.py`、HTML 导出脚本。建议 Python 环境带 `python-pptx`、`pypdf`、`Pillow`。
- HTML 路径另需 Node.js + Electron（`render_batch.js` / `qa_layout.js`）和本机渲染工具。没有 Electron 时见 `references/failure-and-scope.md`，不要伪造渲染通过。

### 安装 / 更新

从技能仓库根目录执行；Linux 与 Windows 都使用 Python 入口（Windows 用 `python` 或 `py -3`）：

```bash
python -m pip install -r requirements.txt
python scripts/install.py

# 安装到自定义技能根目录（可选）
python scripts/install.py --target-root <技能根目录>
```

安装器默认写入 `DSH_SKILLS_DIR` 或 `~/.dsh/skills`；它会先校验仓库、暂存副本再替换旧版本，重复安装的上一个版本保留为带时间戳的备份，且不会修改个人数据目录 `~/.dsh/ppt-sprint-20/`。安装或更新后重启 / 新会话以刷新技能目录。

> 依赖：Python 3.10+；工具与测试依赖见仓库 `requirements.txt`。`D:\...` 或其他 Windows 路径可直接作为参数传入。

## 快速使用

在 agent 会话中直接提出需求即可，例如：

> 帮我按这份模板重做一份 12 页的技术汇报，最终只要 PPTX。

也可显式调用 `/ppt-sprint-20`。

Agent 标准开始方式：

```bash
PY=<带 python-pptx / pypdf / Pillow 的 Python>
SKILL=<本 skill 目录>

# 套模板、可编辑
$PY "$SKILL/scripts/scaffold.py" --dir ./my-deck --slug deck \
  --track native --template /path/to/template.pptx --deliverables pptx \
  --pages 12 --banned-terms "V1,V2"
$PY "$SKILL/scripts/inspect_template.py" --template /path/to/template.pptx \
  --out ./my-deck/template-audit.md

# 从零设计；只交图版 PPTX
$PY "$SKILL/scripts/scaffold.py" --dir ./my-deck --slug deck \
  --track html --deliverables pptx

# 用户明确给截止时间时才记录软预算
$PY "$SKILL/scripts/plan.py" start --dir ./my-deck --budget-minutes 90

# 交付前
$PY "$SKILL/scripts/audit_deck.py" --project ./my-deck
$PY "$SKILL/scripts/verify.py" --project ./my-deck
```

初版完成后填 `qa/review.md`（结论、独立评审、复核人、交付件 SHA256），再跑 `verify.py`；签核后不要再改交付文件。改版先按 `references/revision-loop.md` 写 `revision.md`。

## 项目结构与产物

```text
ppt-sprint-20/
├── SKILL.md
├── README.md
├── LICENSE
├── CHANGELOG.md
├── references/
│   ├── workflow.md
│   ├── template-native.md
│   ├── subagent-contracts.md
│   ├── design-baseline.md
│   ├── revision-loop.md
│   ├── media-and-assets.md
│   ├── evidence-and-terms.md
│   ├── design-options.md
│   ├── quality-checklist.md
│   └── failure-and-scope.md
├── scripts/
│   ├── scaffold.py           新建项目与交付契约
│   ├── plan.py               阶段记录与可选软时间预算
│   ├── verify.py             按交付契约 / QA 证据验收
│   ├── audit_deck.py         媒体 / 禁用词 / 字号 / 备注审计
│   ├── inspect_template.py   模板审计（尺寸、版式、字体、主题）
│   ├── build_index.py / render_batch.js / qa_layout.js
│   ├── export_pptx.py / merge_pdfs.py / contact_sheet.py
├── templates/                项目模板（brief、outline、qa/review、revision、HTML/CSS starter）
└── tests/                    离线工具测试
```

项目里由 `scaffold.py` 生成的主要文件：`brief.md`、`outline.md`、`slides.json`、`notes.json`、`sources.md`、`assets/manifest.json`、`design-record.md`、`qa/review.md`、`README.md`（内部工作版）。`slides.json` 的 `meta.deliverables` 决定最终交付契约；`meta` 还承载 `page_budget`、`banned_terms`、`media_policy`、`subagent_plan` 和 `workflow_version`。

常用覆盖参数：

- `--track native|html`
- `--deliverables pptx,pdf,html,readme`（默认 `pptx`）
- `--slug`（最终文件名前缀）
- `--pages`（页数预算；用户给定预算超页需 `overage_approved` + 理由）
- `--banned-terms`（逗号分隔；禁用词/版本号写入 `meta.banned_terms`）
- `--min-pages` / `--max-pages`（`verify.py` 的硬范围，默认不设最多页数）

## 验证与已知边界

```bash
PY=<带 python-pptx / pypdf / Pillow 的 Python>
$PY -m unittest discover -s tests -v
bash <skill-forge>/scripts/validate.sh --root .
```

- 已覆盖：结构校验、脚本语法、`scaffold` 两条路径、`plan` 有/无预算、`inspect_template`、`verify` 的 native 与 HTML 交付契约（含只交 PPTX、缺文件失败和旧图版项目兼容）；2.2 的禁用词、页数预算、媒体对象/页面标注、子 agent 门槛/独立评审人、QA SHA256 签核与 `audit_deck.py`（共 28 个离线工具测试）。
- HTML 渲染脚本沿用原 Electron 工具链；本次测试不重新执行真实 Electron 渲染，渲染效果仍由实际工作流程中的 `render_batch.js` / `qa_layout.js` 验证。
- 原生模板路径提供模板解析与制作规范；复杂动画、SmartArt、嵌入对象仍建议在 PowerPoint 中直接编辑。
- `add_movie` 写入媒体对象不等于目标 PowerPoint 一定可播放；技能要求记录是否试播，不把“写入成功”当播放验证。
- HTML 图版路径的 `export_pptx.py` 不能嵌入视频；技能会拒绝 `embedded` 声明，需改 native、占位或静态替代并获同意。

## 变更记录

见 `CHANGELOG.md`。设计依据和重构验收记录见仓库根目录 `docs/refactor-v2-spec.md`；本次五个失效模式的案例复盘见 `docs/case-study-20261231.md`。
