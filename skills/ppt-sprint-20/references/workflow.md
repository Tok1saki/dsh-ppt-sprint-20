# 制作流程与命令

本文件描述 `ppt-sprint-20` v2.2 的阶段操作。**没有默认 20 分钟硬时限**；只有 `brief.md` 里的用户截止时间才触发软预算。审美基线见 `design-baseline.md`；改版必须走 `revision-loop.md`。

## 0. 先建项目骨架

`scripts/scaffold.py` 会根据交付契约生成所需文件，不会默认创建四件套。

| 需求 | `--track` | `--deliverables`（默认 `pptx`） |
|---|---|---|
| 用户给了 PPTX 模板，或必须在 PowerPoint 中逐项可编辑 | `native` | 通常 `pptx`（用户要求时再加 `pdf` / `readme`） |
| 从零设计、可接受“图版 PPTX”（每页高清图 + 备注） | `html` | `pptx`、`pdf`、`html`、`readme` 的任意子集 |

```bash
PY=<带 python-pptx、pypdf、Pillow 的 Python>
SKILL=<本 skill 根目录>

$PY "$SKILL/scripts/scaffold.py" \
  --dir ./my-deck --slug deck --title "演示标题" --subtitle "一句话副标题" \
  --track native --template /path/to/template.pptx --deliverables pptx
```

HTML 路径：

```bash
$PY "$SKILL/scripts/scaffold.py" \
  --dir ./my-deck --slug deck --title "演示标题" --subtitle "一句话副标题" \
  --track html --deliverables pptx,pdf
```

- `--deliverables` 只写用户明确要的格式；`readme` 是用户要求交付说明时才算交付物，否则 README 是内部工作版。
- `--pages N` 是页数预算：从 `brief.md` 写入 `slides.json.page_budget`（`source=user`）。超出须用户同意并记 `overage_approved` / `overage_reason`；不是硬上限。
- 已有项目可以沿用：不要重新 scaffold；直接补 `brief.md` / `outline.md` / `slides.json`。

## 1. Brief

先复述再往下做。把以下内容写入 `brief.md`：

- 用户要解决的问题、这份 PPT 要推动的决定或行动；
- 受众与场合（领导汇报 / 外部客户 / 技术评审 / 培训）；
- 中心主张（1–3 句）；必须保留的事实、数字和边界；
- 模板 / 品牌约束；用户材料与授权情况；
- 必须交付的格式，以及用户明确说“不要”的格式；
- 页数预算 / 时长目标，若有；用户截止时间，若有；禁用词 / 术语偏好；未知项与假设；
- **媒体清单**：视频/音频/动画/交互/嵌入字体；必选还是可选、对应页、目标形态（嵌入/占位/静态替代）；没有就写“无”；
- **子 agent 计划**：按 `subagent-contracts.md` 判断是否触发；记录在本轮 `subagent_plan`，不能事后补“已使用”。

如果输入不足以继续且缺口会改变方向，只问**一个**最关键的问题。用户已经授权时，把其余假设写入 brief 后继续，不用为了“完整问卷”停住。

### 可选时间预算

只有用户给出截止时间才设：

```bash
$PY "$SKILL/scripts/plan.py" start --dir ./my-deck --budget-minutes 120
$PY "$SKILL/scripts/plan.py" status --dir ./my-deck
$PY "$SKILL/scripts/plan.py" checkpoint review --dir ./my-deck --note "初版完成，待修 P0"
```

不给 `--budget-minutes` 时只用阶段记录，不会提示“超时”。预算只是软约束：到点先保完整交付、事实和可读性，删低优先级范围并记录，不交半成品。

## 2. Evidence

1. 读原始材料、报告、数据表、用户给的事实清单；把关键数字写进 outline 的来源列。
2. **事实可追溯**：每个关键数字、引用、对比结论都要能落到文件路径、页码 / 行号、命令输出或用户原话；无法追溯就标“待确认”。
3. 图片、图表、截图检查来源和许可；在 `assets/manifest.json` 记录文件、来源、作者、许可；来源不明确时不靠“看起来像网图”使用。
4. 数据对比至少记录：哪两个方案 / 条件、同一变量、样本量、单次还是多次；不要把不同变量混成因果关系。
5. 用户给模板时先做模板审计，见 `references/template-native.md`。
6. 若用户已建立 lab-ledger 台账：先读证据包 `reports/evidence-pack.md`，用 `C-xxxx` / `R-xxxx` 作为结论和运行引用；更新已有 PPT 时先要求/使用台账基线对比人工改动，保留未涉及内容，并把结论 ID 写入备注。不要用整份重生成替代最小更新。
7. 命令来源分级：原始记录 / 按参数重建 / 示意；页面标注；数字带限定词；按 `evidence-and-terms.md` 执行。
8. 用户明确禁用词（版本号、内部叫法、未证实因果）写入 `brief.md` 与 `meta.banned_terms`；最终正文与备注都不得出现。

## 3. Storyline

写 `outline.md`，再动设计。每页至少一行：

```
## 03 ｜ 测试过程 · 1/5
- 核心判断：...
- 最少证据：...
- 视觉任务：一张趋势图 / 三条对比 / 接口图（只要一个主视觉）
- 备注 / 来源：...
```

自检：
- 没有“目的是介绍……/背景介绍”的空页；每页回答一个具体问题。
- 每页只用**一个**主视觉和少量说明。表格不是“把段落装进格子”；表格行 / 列做减法。
- 主结论前置；风险与限制和结论同等醒目，不把限定条件藏到脚注。
- 长文、参数、备用方案移到附录或备注。
- 页数只由受众与问题复杂度决定；没有用户上限时也不要为了显得完整而凑页。

推荐叙事线：问题 → 约束 / 准备 → 过程（每一轮改变了什么、结果如何）→ 证据与结果 → 结论 / 下一步。具体顺序以用户场景为准。

## 4. Design

- **模板路径**：沿用模板版式、母版公共元素、字体与配色。只设计每页的信息结构，不覆盖品牌系统。见 `references/template-native.md`。
- **从零设计路径**：
  - 先读 `references/design-options.md` 的三个轻量方向；
  - 用户还没选方向且没有明确授权直接做时，先给 3 张方向样张（每方向 1–2 页）；
  - 用户已经授权直接做、时间紧、只要一版或只要 PPTX 成品时，可按合适方向直接推进，并在设计记录中写明理由，不为流程形式耽误交付。
- 先写清：标题与正文层级、主 / 次 / 辅助色、页面栅格、表格与图表规则、图片裁切规则、页脚处理。
- 先读 `design-baseline.md`：正文默认 16pt、18pt 才强调；单焦点、三秒读、留白、节奏、16pt 底线；不是“字大即大气”。
- 用一页最复杂的页面做样板并渲染；样板通过后再批量生产。
- 设计要求服务于信息可读性；禁止装饰性图表、无意义大数字、每页都强调红色。

## 5. Production

### 5.1 native 路径（套模板 / 原生可编辑）

主流程：

```bash
$PY "$SKILL/scripts/inspect_template.py" \
  --template ./my-deck/template.pptx --out ./my-deck/template-audit.md
```

然后按 `references/template-native.md` 用 python-pptx 或 PowerPoint 自身制作。输出应为 `{slug}.pptx`（或 `slides.json` 里约定的路径 / 名称）。

如果用户需要保留模板的交互 / 动画 / 复杂 SmartArt，优先在 PowerPoint 中编辑模板；脚本只适合结构清晰的原生表格、文本、图片和基本形状。

### 5.2 html 路径（从零设计 → 图版 PPTX）

1. 在 `slides/` 写 1920×1080 HTML 页；设计系统与内容分离。
2. 渲染检查：需要 Electron（DSH 自带或本机 `electron` 可执行文件）：

```bash
electron "$SKILL/scripts/render_batch.js" --dir slides --out final-shots --pdfdir .tmp-pdf --wait 900
electron "$SKILL/scripts/qa_layout.js" --dir slides --out .tmp-qa/layout-report.json
```

   - 渲染脚本会同时产出逐页 PNG 和逐页 PDF；命令以项目目录为工作目录。
   - 如果本机 Electron 不能运行，见 `references/failure-and-scope.md`；不要假装截图通过。
3. 人工逐页看 `final-shots/`；修复 P0（溢出、裁切、重叠、缺字、关键数据错误）。
4. 导出：

```bash
$PY "$SKILL/scripts/export_pptx.py" --shots final-shots --out deck.pptx --title "演示标题" --notes notes.json
$PY "$SKILL/scripts/merge_pdfs.py" --dir .tmp-pdf --out deck.pdf --expect <页数>
$PY "$SKILL/scripts/build_index.py" --project . --template "$SKILL/templates/deck_index.html"
```

   - 只有用户要求对应格式时才保留 / 交付相应输出；内部 HTML 仍可保留用于修改和重渲染。
   - HTML 路径的 PPTX 每页是高清图片 + 备注，**不能逐项编辑**；在 brief 中明确告知用户。

### 5.3 图表、图片与备注

- 能用原生文本 / 形状 / 表格表达就不截图；实时数据必须注明来源与统计口径。
- 图片必须保留宽高比；不拉伸，不把低分辨率图放大到糊。
- 每页视觉只用一种主图形；辅助色只做强调，不做第二套视觉系统。
- 备注写来源、口径、可能被问到的问题；不要把关键限定全藏到备注里。
- 视频/媒体：按 `media-and-assets.md` 先探测再承诺；native 的 `add_movie` 不等于可播放；HTML 图版不能嵌视频；用 `media_policy` 记录嵌入/占位/静态替代及用户同意。

## 6. Review

- 内容审：数字、用词、因果、对比是否成立；是否把单次观察说成稳定结论；是否遗漏反例 / 未测项。
- 视觉审：逐页看渲染图；标题是否遮挡 logo；文字是否出界；表格是否挤压；上下页是否像同一套；有没有多余脚注、重复数字、每页都在喊“重点”。
- 自动校验：

```bash
$PY "$SKILL/scripts/verify.py" --project ./my-deck
```

`verify.py` 会读取 `slides.json` 的 `track` 与 `deliverables`，只硬性检查用户要求的交付物，并检查对应的 QA 证据。内部文件缺省不影响交付契约，但会在输出中给出提示。

   - 2.2 项目还会检查：`banned_terms`（正文+备注，命中即失败）、页数预算超限（含 `source=user` 缺目标）、`media_policy`（要求嵌入却无媒体对象 / 必需媒体用 `static` / 海报或占位未获同意或缺页面标注 / HTML 路径声明嵌入视频）、`typography` 覆盖基线需理由、`subagent_plan`（门槛、独立评审、参与者；无法独立评审应停并告知，不能自行降级）、`qa/review.md`（结论、独立评审及评审人、交付件 SHA256）。旧项目缺这些字段时按旧契约兼容；显式 `<2.2` 版本需 `--legacy`。
   - 媒体/禁用词/字号分布可先跑：`python scripts/audit_deck.py --project <project>`。

发现后按 `references/quality-checklist.md` 分级：P0 必修；P1 修到不影响理解；P2 记入遗留。时间不够时不能把 P0 留到最终交付。

## 6.5 改版 / 二次修改

任何已交付后的修改（改字号、加视频、删页、换风格、改关键数字）按 `references/revision-loop.md`：重读 skill 与约束 → 写 `revision.md` → 重核证据 → 重做设计/渲染 → 独立评审 → 重跑 `verify.py` / QA → 说明差异。不要只做全稿替换或复用旧 QA。

## 7. Delivery

- 只把用户要求的文件作为最终交付；其他都标注为内部工作 / QA 产物。
- 跑 `verify.py`；失败就先修。
- 改版交付前，`qa/review.md` 的 SHA256 指向最终文件；签核后不再改 PPTX。
- 回复草稿：
  - 一句话结果（做了什么、现在处于什么状态）；
  - 核心结论 / 3 条以内关键信息；
  - 交付文件与位置；
  - 已知限制 / 未验证项 / 需要用户决定的事项。

若用户只要一个 `.pptx`，不要在最终回复里堆 PDF / HTML / README 的下载链接，也不要把内部 README 当成交付失败项。

## 附：路径选择速查

| 情况 | 推荐路径 | 成果形态 |
|---|---|---|
| 用户给的 `.pptx` 模板不能改版式 | native | 原生可编辑 PPTX，沿用母版和版式 |
| 用户要在 PowerPoint 里改每个字 / 每张表 | native | 原生文本、表格、图形、图片 |
| 从零做视觉驱动型演示，图版可接受 | html | HTML 母版 + 截图 PDF + 图版 PPTX |
| 用户只关注内容、页数少、无模板 | 优先考虑 native 快速版 | 干净文字页 / 轻量图表，避免过度设计 |
| 用户只要 PDF 阅读版 | html 或 native | 以 PDF 为主交付，不默认追加四件套 |
