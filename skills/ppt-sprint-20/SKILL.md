---
name: ppt-sprint-20
description: "制作、重做、改版或优化演示文稿的高质量 PPT 工作流。技能名沿用 ppt-sprint-20（20 不是硬性时限）：先复述目标与核心问题，再组织证据、故事线、设计、制作和验收；支持套用既有模板的原生可编辑 PPTX，也支持从零设计的 HTML 渲染路径，并按需并行子 agent。适用于做 PPT、做幻灯片、演示文稿、汇报材料、PPT 重构/改版/二次修改，包括改字号、换风格、增删页、加视频/媒体、替换图片、改关键数字；普通问答、只查资料或仅阅读 PPT 内容时不启动制作流程。"
license: MIT
disable-model-invocation: false
metadata:
  version: "2.2.0"
  owner: "dsh-ppt-sprint-20"
  time_policy: "quality_first; no built-in deadline"
  default_deliverables: "pptx"
---

# PPT Create｜高质量演示文稿制作

这是 `ppt-sprint-20` v2.2（显示名 **PPT Create**）。**“20”是沿用的技能名，不是 20 分钟硬限时。** 默认先保证事实、叙事和可读性，再按任务难度安排速度；只有用户给出截止时间时才设软预算。

> 所有项目的审美与字号基线见 `references/design-baseline.md`。默认正文 16pt，18pt 只作强调；任何“改一版/改字号/加视频/删页/换风格”都按 `references/revision-loop.md` 重新进入流程，不做静默补丁。

## 何时启动与停止
- 启动：用户明确要求制作 / 重做 / 大幅优化 PPT、幻灯片或演示文稿，或明确调用 `/ppt-sprint-20`。保留原有自动触发词；仅问“第 3 页数据什么意思”、普通问答、只查资料时**不启动**制作模式。
- 制作路径未指定时按 `references/workflow.md` 选制作路径；不要默认做四件套。
- 停止：用户说“停止 / 结束 / 先不做了 / 退出该技能”时立即停止新增动作，汇报已完成与遗留项。
- 退出条件：用户确认交付完成，或任务被明确取消 / 替代。

## 硬规则（必须遵守）
1. **先复述再动手**：开工前用 2–4 句话复述目标、受众 / 用途和要解决的核心问题。用户尚未明确授权时，等确认；用户已说“开始 / 直接做”时，复述后继续并记录假设，不反复卡在确认。不要用“已在处理”代替复述。
2. **只交付用户要求的格式**：用户只要 `.pptx` 就只交 `.pptx`；临时渲染、HTML、PDF、README 等内部 QA 文件不是默认交付物。用户明确要求时才交付多格式。
3. **不编造 / 证据契约**：不编造事实、数据、引用、出处、用户选择或验证结果。未知、推测、未运行、未实测必须标注；不要把“能生成”说成“已验证 / 可靠”。命令标明“原始记录 / 按参数重建”；用户明确禁用的版本号、内部叫法、未证实因果词写入 `banned_terms`，不得出现在正文或备注。按 `references/evidence-and-terms.md`。
4. **模板不可擅自替换**：用户给了模板（`.pptx` / `.potx` / 品牌规范），必须用其母版、版式、字体、配色和占位符；先解析，再改内容。不得换成无关设计系统。
5. **审美第一；16 默认，18 才强调**：在事实与用户硬约束内，视觉决策先服务秩序、层级、留白、节奏与可读性；不以“信息完整/模板习惯/页数多”为拥挤辩护。正文默认 16pt，18pt 只用于结论句/关键判断/关键数字；不改用 18pt 铺满表格、提示词、长文或整页。放不下先删冗余/拆页/移备注，不把正文缩到 16 以下。详见 `references/design-baseline.md`。
6. **子 agent 按门槛用，不能装样子**：新稿、改版、加视频/媒体、跨来源核对证据、≥8 页或结构/风格大改，至少启动一个独立子 agent（证据核对 / 设计或媒体审计 / 只读评审），并至少一次独立评审；小改不强制，但要在 `subagent_plan` 记录“不需要”的理由。主 agent 负责叙事、整合与最终质量；启动前告知数量/分工/写入范围；不得用主 agent 自审冒充独立评审，也不得为记录造假。见 `references/subagent-contracts.md`。
7. **改版 = 重新进入流程**：改字号/页数/风格/视频/关键数据，或任何已交付后的修改，先重读 skill 与项目约束、写 `revision.md`、重核证据、重看渲染；不得只做全稿替换或复用旧 QA。见 `references/revision-loop.md`。
8. **媒体能力先探测**：视频/音频/动画/交互/嵌入字体在 Brief 就列出并探测；native 可 `add_movie` 不等于可播放，HTML 图版路径不能嵌视频。海报帧不能冒充视频；要留空/静态替代必须用户同意并记录 `media_policy`。见 `references/media-and-assets.md`。
9. **质量优先，时间自适应**：用户未给时限时，不设默认倒计时、不为了快而省 QA；用户给了时限时，用 `plan.py` 设软预算，先保完整、证据和验收，时间紧时删低优先级范围并记录。
10. **不主动外传 / 不擅自发布**：用户材料、品牌模板和内部数据不上传到外部服务；不擅自 `git push`、创建公开仓库或发布 Release。
11. **验收看结果，不看文件存在**：交付前必须 `verify.py` 通过；新增的禁用词、页数预算、媒体对象、子 agent 记录、QA 签核（含交付件 SHA256）按 `slides.json` / `qa/review.md` 校验；P0/P1 未修不能交付。

## 流程

### 0. Brief：确认目标、受众与交付契约
- 记录到 `brief.md`：目的 / 核心问题、受众与场合、期望行动、证据边界、页数与时长、模板、**交付格式**、可选截止时间、**页数预算**、**禁用词/术语**、**媒体清单**、**子 agent 计划**。
- 关键信息缺失时，先问**一个**最影响结果的问题；其余可验证假设写入 brief，不拖成问卷。
- 用 `scripts/scaffold.py` 新建项目（已有项目直接沿用）。若用户给模板，把模板副本放进项目并用 `scripts/inspect_template.py` 解析。
- 用户已给出截止时间时才设置软预算：
  `python scripts/plan.py start --dir <project> --budget-minutes <N>`
  未给截止时间则不需要 `--budget-minutes`，`plan.py status` 只记录阶段，不制造倒计时压力。

### 1. Evidence：证据与素材
- 先读用户提供的原始材料；能核对的数字、来源、截图先标来源。区分“原文事实 / 推断 / 待确认”。
- **有实验台账时**：若用户已用 lab-ledger 建账，先读台账导出的 `reports/evidence-pack.md`（或让用户指路），以 `C-xxxx` / `R-xxxx` 引用结论和运行；更新已有 PPT 前，先用台账对比基线、列出用户手工改动，保留未涉及页面并按最小必要改动修改，把相关 `C-xxxx` 写入演讲者备注。不要未经确认就整份重生成并覆盖手工修改。
- 图片 / 数据授权：记录来源、许可或“用户提供”；外部素材遵守 `references/workflow.md` 的授权检查。
- 模板先审计：尺寸、版式、占位符、字体、主题色、母版公共元素；只删示例页，不删母版资源。

### 2. Storyline：先故事线，后设计
- 写 `outline.md`：每页 = **一个核心判断 + 最少必要证据 + 视觉任务 + 备注**；删掉重复、无结论、只撑页数的页。
- 结构按受众决策链组织，不套固定章节；默认把细节和长文移入备注或附录。
- 页数服从用户上限和内容需要，不默认 12–18 页；无上限时以“每页有新信息”为准。
- 用户给的页数写入 `page_budget.target`（`source=user`）；超出须用户同意并在 `slides.json` 记 `overage_approved` / `overage_reason`。自定页数只是软目标。

### 3. Design：版式与视觉系统
- 先读 `references/design-baseline.md`：单焦点、三秒读、留白、节奏、16 默认/18 强调、反模式。它是所有项目的基线，不是某套模板的审美。
- 模板路径：沿用模板，按 `references/template-native.md` 设计页面语法；不要重做母版或 logo。
- 无模板且是新视觉：默认先给轻量方向样张（见 `references/design-options.md`）；用户已明确授权直接做 / 时间紧 / 只做一版时，可选一个最合适方向并记录理由，不强行多轮走秀。
- 先冻结字号、颜色、网格、标题 / 正文 / 注释层级，再批量排版。正文 **16pt 默认、18pt 才强调**；正文不靠缩小字号硬塞；18pt 不得导致换行/挤压，否则改文案或拆页。模板/用户指定不同字号时记录覆盖。
- 用户要求“设计 / 重做 PPT”时，先把可读性和信息层级修好；**不要用花哨图表替代核心判断**。

### 4. Production：制作
- 两条路径二选一，详细命令见 `references/workflow.md`：
  - **native 路径**：用户给了 PPTX 模板，或要求 PowerPoint 内逐项可编辑。用 python-pptx / 模板原生文字与形状制作，最后渲染抽检。
  - **html 路径**：从零设计、需要高视觉自由度、允许以 HTML 为设计母版；用 HTML 页面 → 截图 → 图版 PPTX（可另附 PDF）。图版 PPTX **不是逐项可编辑**，必须在 Brief 中告知用户。
- 主 agent 自己负责叙事顺序、标题、关键页和最终验收；子 agent 默认可承担：资料核验 / 大纲建议、独立视觉方向、指定页或图表、只读评审。启动前按 `references/subagent-contracts.md` 告知数量与分工。
- 每完成一页 / 一批就检查一次；不要等全套做完才发现字号、模板或数据错误。
- 视频/媒体按 `references/media-and-assets.md` 执行；不能嵌入就明确占位/静态替代并获同意，记录在 `media_policy`。
- 页面上的命令/数字/结论按 `references/evidence-and-terms.md` 标注来源与限定词；禁用词在最终稿和备注中均为零。

### 5. Review & QA：验收
- 内容：逐页核对来源、数字、因果、限定词；检查“这一页想让观众记住什么”是否清楚。
- 视觉：用渲染图逐页人眼检查标题换行、文字溢出、表格压线、图片裁切、对比度、页脚遮挡、对齐与间距；自动检查不能替代人眼。
- 若来自 lab-ledger 的既有 PPTX：用其 `deck diff` / `deck map` 复核人工改动和页面与结论 ID 的对应关系，并保留新的基线快照；台账对比不替代渲染检查。
- 模板路径抽取渲染（LibreOffice / PowerPoint），HTML 路径先 `qa_layout.js` 再抽检截图。全量清单见 `references/quality-checklist.md`。
- 发现问题分级：P0 阻断交付必须修；P1 明显影响理解修到可接受；P2 可记入遗留，不无限扩张范围。
- 联系表看全稿节奏与一致性，原尺寸单页看细节；安排至少一个独立子 agent 评审（触发门槛见硬规则 6），并把评审/采纳情况写进 `qa/review.md`。
- 运行 `python scripts/audit_deck.py --project <project>` 做媒体/禁用词/字号审计；`verify.py` 校验 `banned_terms`、`page_budget`、`media_policy`、`subagent_plan`、`qa/review.md`（含交付件 SHA256）。未通过不能交付。
- 改版/二次修改：先按 `references/revision-loop.md` 写 `revision.md`，再重渲染、重验收；不能只改字号后复用旧图。

### 6. Delivery：交付
- 只交约定格式，文件放到清楚、可找到的位置；如同时有 QA 渲染，说明它们是内部文件而非默认交付。
- 交付前跑 `python scripts/verify.py --project <project>`；失败就修，或在说明中明确未通过项 / 限制，不伪造通过。
- 最终回复用中文：说明结果、关键判断、文件位置、已知限制 / 未验证项。用户要求下一步讨论时，给出具体可选方向。
- 已交付过的版本再改：说明改了哪些页/哪些没改、页数/字号/媒体是否变化、是否经同意；不要只给一个“已更新”。

## 工具入口

Scripts 以本 skill 根目录为基准（下文 `$SKILL`）；项目目录用户可读。

| 脚本 | 用途 |
|---|---|
| `scripts/scaffold.py` | 新建 `html` 或 `native` 项目骨架，生成 brief / outline / slides.json / notes.json / 素材清单 |
| `scripts/plan.py` | 可选时间预算与阶段记录；不设硬截止；`finish` 可生成制作记录 |
| `scripts/verify.py` | 按 `slides.json` 的交付契约与 QA 证据检查；**只强制用户要求的交付物** |
| `scripts/inspect_template.py` | 解析 `.pptx` 模板的尺寸、版式、占位符、字体、主题色，输出 Markdown 审计 |
| `scripts/audit_deck.py` | 审查 PPTX/项目：图片与视频对象、媒体策略、禁用词、占位符、字号分布、备注覆盖 |
| `scripts/build_index.py` / `render_batch.js` / `qa_layout.js` / `export_pptx.py` / `merge_pdfs.py` / `contact_sheet.py` | HTML 路径的汇总页、渲染、布局检查、PPTX / PDF 导出与联系表（沿用现有工具链） |

快速开始：

```bash
PY=<带 python-pptx / pypdf / Pillow 的 Python>
SKILL=<本 skill 根目录>

# 套模板 / 要可编辑 PPTX
$PY "$SKILL/scripts/scaffold.py" --dir ./my-deck --slug deck --track native --template /path/to/template.pptx
$PY "$SKILL/scripts/inspect_template.py" --template /path/to/template.pptx --out ./my-deck/template.md

# 从零设计、HTML 渲染 → 图版 PPTX
$PY "$SKILL/scripts/scaffold.py" --dir ./my-deck --slug deck --track html --deliverables pptx

# 用户给了截止时间，才建立软预算
$PY "$SKILL/scripts/plan.py" start --dir ./my-deck --budget-minutes 45

# 交付前
$PY "$SKILL/scripts/verify.py" --project ./my-deck
```

## 输出与完成标准（一句话版）
- 内容可靠：事实、出处、边界和不确定项诚实；每页有清晰判断，不是材料堆。
- 形式可读：标题不撞、正文不挤、表和图像不压字；模板品牌一致；观众不需要读完整段文字才知道重点。
- 交付契约：`slides.json` 中的 `deliverables` 与真实文件一致；`verify.py` 通过；用户只要求 PPTX 时就只交 PPTX。
- 失败诚实：未测项、降级、时间取舍写清楚；不把未完成包装成完成。

## 参考文件
- `references/workflow.md`：完整阶段操作、路径选择、命令与交付检查。
- `references/template-native.md`：套模板原生制作步骤、排版与渲染验收。
- `references/subagent-contracts.md`：子 agent 何时用、如何分工与合并。
- `references/design-options.md`：轻量视觉方向模板（仅无模板新设计）。
- `references/quality-checklist.md`：内容 / 视觉 / 导出 / 交付验收清单。
- `references/design-baseline.md`：跨项目的审美基线（16 默认/18 强调、单焦点、留白、节奏、反模式）。
- `references/revision-loop.md`：改版/二次修改的触发、分级、`revision.md` 与交付差异说明。
- `references/media-and-assets.md`：视频/音频/交互/字体的能力探测、占位/静态替代与 `media_policy`。
- `references/evidence-and-terms.md`：证据状态、命令来源、禁用词、术语与限定词。
- `references/failure-and-scope.md`：缺信息、模板损坏、无渲染工具、超时、缩范围、停止条件。
