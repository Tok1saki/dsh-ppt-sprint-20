# {{TITLE}}

{{SUBTITLE}}

> 内部工作版 README。除非 `slides.json` 的 `deliverables` 包含 `readme`，否则它不是最终交付物。

## 当前项目
- 项目目录：`{{SLUG}}` 项目
- 制作路径：`{{TRACK}}`
- 交付契约：{{DELIVERABLES}}
- 目标页数：{{PAGES}}
- 生成时间：{{DATE}}

## 目录
- `brief.md`：目标、受众、边界、模板约束与交付契约
- `outline.md`：故事线与逐页结构
- `slides.json` / `notes.json`：项目元数据、页面状态与讲稿备注
- `sources.md` / `assets/manifest.json`：事实来源与素材授权
- `design-record.md`：视觉 tokens、方向选择与授权记录
- `renders/`：内部渲染与 QA（不是默认交付物）
- HTML 路径另有：`slides/`、`final-shots/`、`index.html`
- 原生模板路径另有：`template.pptx`、`template-audit.md`

## 交付说明
- 最终只交付 `slides.json` 中列出的格式：{{DELIVERABLES}}。
- HTML 路径的图版 PPTX 每页是高清图片 + 备注，可在 PowerPoint 中改备注但不能逐项编辑文字；要逐项可编辑请使用 native 路径。
- 交付前运行：`python scripts/verify.py --project <本项目目录>`。
