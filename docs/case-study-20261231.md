# 案例复盘：一份 17 页汇报暴露的五个流程问题

> 这是触发 v2.2 改版的真实使用场景。为保持仓库公开可用，隐去了公司、内部数据和具体视频内容，只保留失效模式与改法。

## 背景

用户用 `ppt-sprint-20` 做一份 17 页中文技术汇报，随后提出“正文统一改大、按重要程度用更大字号”的要求。原技能只在硬规则里写了“正文不靠缩小字号硬塞”，没有默认字号体系；改版时助手直接批量调整字号，页面从 17 页膨胀到 19 页，提示词页挤成整页小字。之后又出现：

- 用户问“视频插入了吗”，助手只放了海报帧；
- 17 页的稿没有启动任何子 agent 评审，结尾却写“独立评审”；
- 用户指出“你是不是没读 skill”，并要求以后遇到“改字号/删页/加视频”也必须重新读取。

这些不是“模型不认真”，而是技能没有把正确的默认值、触发条件和验收证据写死。下面逐项对应到 v2.2 的改动。

## 1. 改字号 → 页面膨胀，但没人被要求重新走流程

**之前没做好**

- 默认字号只有一句“不要缩小字号”，没有“平时 16、重要才 18”的决策规则；
- 用户说“改字号”时，没有把它识别为改版，skll 没有重读，也没有重新看联系表；
- 页数从 17 变 19，没有页数预算或“超页要说明”。

**怎么改**

- `design-baseline.md` 明确：正文默认 16pt，18pt 只用于结论/关键判断/关键数字；整页 18pt、把表格/提示词铺成 18pt 属于反模式。
- `SKILL.md` 的 description 与启动条件补上“改字号、换风格、增删页、加视频、改关键数字”等触发词。
- `revision-loop.md` 把任何已交付后的修改定义为改版：重读 skill 与约束 → 写 `revision.md` → 重核证据 → 重渲染 → 独立评审 → 重跑 `verify.py`。
- `scaffold.py` 写入 `page_budget`（用户给定页数才作硬预算）；`verify.py` 对“用户给定预算但超页且未批准”直接 FAIL。

**怎么验证**

- 自动化：`test_v22_page_budget_overage_fails_when_user_given` 覆盖“5 > 4”；`audit_deck.py` 输出实际字号分布，供 QA 对照基线；
- 文档：`references/design-baseline.md` / `revision-loop.md` 给出改版分级和禁止事项；
- 流程：本次改版之前的问题没有被“自动修好”，而是被写进必须重新走的检查点；未重做整份 18pt PPT，因此不宣称“新流程已修复该稿”。

## 2. 提示词页挤、版本号争议，反映“页面没按内容类型分语法”

**之前没做好**

- 两段长提示词被塞进同一页；字号放大后直接换行、压字；
- 页面上残留了用户不想展示的版本号（V1/V2）；用户要求“不要展示”，但禁用词只存在于口头约定，没有进入验收。

**怎么改**

- 基线允许“长提示词/附录”作例外，但要求 16pt、段落可辨、行宽不过长；放不下就拆页，不靠缩字或压行高。
- `evidence-and-terms.md` 要求用户明确的禁用版本号/内部叫法写入 `banned_terms`；`verify.py` 扫正文与备注，命中即 FAIL 并报页码/词。
- QA 签核必须记录交付件 SHA256；签核后再改文件会被 `verify.py` 发现（防止“旧 QA 配新稿”）。

**怎么验证**

- 自动化：`test_v22_banned_terms_fail_on_slide_and_notes`（含页码）、`test_v22_embedded_movie_passes_and_hash_tamper_fails` 验证签核后改动会失败；
- 实际案例中，版本号确实被移除、提示词被拆成两页；但这是在旧流程下由用户反复纠正完成的，不能作为“v2.2 自动完成”的证据。

## 3. 用户要视频，最终只给了海报帧

**之前没做好**

- 没有在 Brief 阶段问“视频必须嵌入，还是可以留空/静态替代”；
- 没有先探测 PPTX 媒体能力，也没有在验收里检查媒体对象；
- 页面视觉像视频，实际只有静帧，导致“已插入视频”的误判。

**怎么改**

- `media-and-assets.md` 定义四种状态：`embedded` / `placeholder` / `poster_only` / `static`；
- 任何状态都要写入 `slides.json.media_policy`：`required` 必须明确 true/false；`poster_only` / `placeholder` 都需 `fallback_approved` + 理由，且 `label` 出现在指定页；
- `verify.py` 对“声明 embedded 但页面无 MEDIA/WEB_VIDEO 对象”直接 FAIL；对 HTML 图版路径声明嵌入视频直接 FAIL；
- `audit_deck.py` 报告实际图片/媒体对象数量，防止“页面看起来像视频”。

**怎么验证**

- 自动化：`test_v22_media_policy_rejects_fake_embedded_and_unapproved_poster`、`test_v22_embedded_movie_passes_and_hash_tamper_fails`（用真实 `add_movie` 媒体对象）和 `test_audit_deck_reports_media_terms_and_font_sizes`；
- 已知边界：`add_movie` 成功不等于目标 PowerPoint 一定可播放；真实播放/编码兼容仍需在目标机试播。技能要求记录“是否试播”，不把写入当播放验证。

## 4. 17 页的稿没有子 agent，结尾却像“有独立评审”

**之前没做好**

- 子 agent 规则是“可选”；没有明确哪些任务必须用；
- 没有 `subagent_plan`，也没有独立评审记录；
- 主 agent 自审与独立评审混为一谈。

**怎么改**

- `subagent-contracts.md` 给出触发门槛：新稿 ≥8 页、大改版、媒体、跨来源证据、关键结论变化，至少 1 个独立子 agent + 1 次独立评审；小改可不启动，但必须写 `needed=false` 与理由。
- `slides.json.subagent_plan` 记录 `needed`、`reason`、`agents`、`independent_review`；`verify.py` 检查字段完整性、≥8 页/改版/必需媒体时 `needed` 不能为 false、`needed=true` 时 `independent_review` 必须为 true，以及 `qa/review.md` 的“独立评审：是”和“独立评审人”已填；**不核对评审人名字是否与 agents 名单中的同一人**（当前仍靠 QA 人审）；
- `qa/review.md` 要求写独立评审人、结论与采纳情况；主 agent 自审不能填“独立评审：是”。

**怎么验证**

- 自动化：`test_v22_missing_subagent_review_fails` 覆盖“声明需要但 agents 为空”；
- 实际：v2.2 改版期间启动了一个只读 `baseline-reviewer`，它指出了“改版触发词缺失、16pt 与模板冲突、海报/视频检查、旧项目兼容、QA 只看文件存在”等问题；这些问题被逐项采纳或记录为限制。它没有改文件，因此“独立评审”名副其实。

## 5. 验收只看“文件在不在”，防不住偷懒

**之前没做好**

- `verify.py` 主要查文件存在、页数、格式；禁用词、媒体、子 agent、签核都不在硬门禁里；
- QA 只存在一个文件，没有要求结论、复核人、哈希；
- 旧项目兼容没有分层，严格检查可能一上来把旧稿全判失败。

**怎么改**

- 新增 `workflow_version` 门禁：2.2 项目才启用严格项；旧项目走旧契约并提示，不破坏既有交付；
- 严格项：`banned_terms`、`page_budget`（含 `source=user` 缺 target）、`media_policy`（含 static/占位/海报页面标注）、`typography` 覆盖理由、`subagent_plan`（门槛/独立评审）、`qa/review.md`（结论/独立评审/独立评审人/复核人/SHA256）、`sources.md` / `brief.md` / `outline.md` 非空且无模板占位；
- `audit_deck.py` 独立给出媒体对象、禁用词、字号分布、占位符、哈希状态，作为 `verify.py` 的“镜子”。

**怎么验证**

- 23 个离线工具测试通过（含 8 个 v2.2 新增契约测试）；仓库结构校验、安装器测试、`validate_skill.py` 通过；
- 旧项目兼容：原 17 页项目、HTML 截图路径、legacy `slides.json` 测试仍按旧契约 PASS；未把“兼容”写成“新门禁也适用于所有旧项目”。

## 没有回避的边界

- **16pt 不是所有模板的绝对下限**：模板/用户明确指定时以模板/用户为准，需在 brief / design-record 记录覆盖；基线提供默认值与理由，不静默篡改模板。
- **字号分布目前靠 audit 报告 + QA 人眼/签核**，没有在 `verify.py` 里做“正文 run 必须等于 16”的硬判——因为模板、标题、脚注、表格和提示词例外太多，硬判会制造误报；`verify.py` 只校验 `typography.source` 不是 baseline 时必须有 `override_reason`；QA 清单明确要求检查 18pt 是否导致换行挤压。
- **HTML 路径的视频**：现有 `export_pptx.py` 不能嵌入视频；技能会直接拒绝 `embedded` 声明并建议 native/占位/静态替代，没有声称 HTML 路径支持视频。
- **PowerPoint 播放**：本仓库 CI 没有 Windows PowerPoint；`add_movie` 写入与对象检查已测，真实播放兼容需目标机人工试播。
- **本次 18pt PPT 没有重做**：用户先暂停 PPT、转向改造 skill；因此案例只用于说明规则如何被触发与验证，不宣称已修复那份旧稿。

## 规则落点速查

| 失效模式 | 新规则 / 校验 | 验证方式 |
|---|---|---|
| 改字号不重走流程 | `revision-loop.md`、触发词、`revision.md` | 文档 + 契约测试（页数/哈希） |
| 全篇 18pt、表格换行 | `design-baseline.md` 16/18 规则、QA 清单、audit 字号分布 | QA 签核 + audit 报告 |
| 版本号/禁用词残留 | `banned_terms` + `verify.py` 扫描正文/备注 | `test_v22_banned_terms...` |
| 海报冒充视频 | `media_policy` 四态、`verify.py` 媒体对象检查、audit | 媒体契约测试 + 真实 `add_movie` |
| 没有子 agent/独立评审 | `subagent_plan`、`qa/review.md`、门槛表 | `test_v22_missing_subagent_review_fails` |
| 假 QA / 旧 QA 配新稿 | SHA256 签核、`qa/review.md` 结论/复核人 | 哈希篡改测试 |
| 旧项目被严格项误杀 | `workflow_version=2.2` opt-in | 旧项目兼容测试 |
