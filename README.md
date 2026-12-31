# dsh-ppt-sprint-20 · PPT Create

面向 DeepSeek Harness（DSH）的高质量 PPT 制作、重构技能包。技能名沿用 `ppt-sprint-20`，**但“20”不是硬性时限**；流程以质量优先、时间自适应和真实交付契约为核心。

本仓库既是可安装的技能包，也是可发布、可校验、可维护的标准仓库：技能本体位于 [`skills/ppt-sprint-20`](skills/ppt-sprint-20/SKILL.md)，仓库根目录提供 Linux/Windows 通用的安装器、校验器、测试、贡献流程和 CI。

## v2 能力要点

- **v2.2：审美与字号基线**：`design-baseline.md` 统一单焦点、三秒读、留白、节奏、反模式；**正文默认 16pt，18pt 只作结论/关键判断/关键数字的强调**，不把整页铺成 18；模板/用户指定时记录覆盖。
- **v2.2：改版重走流程**：改字号、换风格、增删页、加视频、改关键数据都按 `revision-loop.md` 重读 skill、写 `revision.md`、重核证据、重渲染、重验收；不做静默补丁。
- **v2.2：媒体能力先探测**：视频/音频/交互/字体在 Brief 列清单；海报帧不能冒充视频；占位/静态替代需用户同意并写 `media_policy`，HTML 图版路径不能嵌入视频。
- **v2.2：验收硬门禁**：`verify.py` 校验禁用词、页数预算、媒体对象、子 agent 记录、QA 签核（含交付件 SHA256）；`audit_deck.py` 审计媒体/字号/占位符。旧项目按旧契约兼容。
- **目标先确认**：开工前复述目标、受众、核心问题与交付格式；用户已授权时直接继续并记录假设，不反复卡在确认。
- **只交用户要的**：默认只交付 `.pptx`；PDF、HTML、README 只有用户明确要求时才算交付物。
- **两条路径**：`native` 沿用用户模板的母版、版式、字体与占位符，交付可编辑 PPTX；`html` 从零设计，HTML 渲染为 PDF/截图后生成图版 PPTX（每页高清图 + 备注，不逐项可编辑）。
- **时间自适应**：不内置 20 分钟倒计时；用户给出截止时间时，才用 `plan.py` 记录软预算，优先保证事实、叙事和验收。
- **按契约验收**：`verify.py` 检查用户要求的交付物与对应 QA 证据，不再强制四件套。
- **模板与质量**：`inspect_template.py` 解析 PPTX 尺寸、版式、占位符、字体与主题色；复杂动画、SmartArt 等仍需在 PowerPoint 中复核。
- **触发方式**：保留自动触发词（`disable-model-invocation: false`）。需要仅显式调用时，修改 `skills/ppt-sprint-20/SKILL.md` 中该字段为 `true` 后重新安装。

完整说明见 [技能 README](skills/ppt-sprint-20/README.md)；设计依据见 [docs/refactor-v2-spec.md](docs/refactor-v2-spec.md)；本次五个失效模式的案例复盘见 [docs/case-study-20261231.md](docs/case-study-20261231.md)；验证记录见 [docs/verification.md](docs/verification.md)；平台边界见 [docs/PLATFORMS.md](docs/PLATFORMS.md)。

## 环境要求

- Python 3.10+（Linux 与 Windows 通用）。
- 工具脚本与测试依赖见 [requirements.txt](requirements.txt)：固定版本 `python-pptx==1.0.2`、`pypdf==6.21.4`、`Pillow==12.3.0`。
- Linux 与 Windows 的验证/安装入口都是 Python；Bash 仅用于可选的 `scripts/*.sh` 包装。
- HTML 路径的 Electron 渲染器、LibreOffice/PowerPoint、ffmpeg 等属于任务环境可选工具；本仓库 CI 不安装 Electron，也不把它们计作已通过项。

## 安装与更新

在仓库根目录执行。先安装依赖（或让安装器显式安装依赖）：

```bash
python -m pip install -r requirements.txt
python scripts/install.py
```

安装到自定义技能根目录（Linux 用临时目录示例，Windows 把路径换成临时目录即可）：

```bash
python scripts/install.py --target-root <技能根目录>
```

- 默认目标是 `DSH_SKILLS_DIR`；未设置时是 `~/.dsh/skills`。
- 安装器会先校验源仓库与暂存副本，再替换 `ppt-sprint-20`；失败不会破坏现有安装。
- 重复安装会把旧目录移到目标根父目录下的 `.skill-backups/` 并带时间戳备份。
- 个人数据目录 `~/.dsh/ppt-sprint-20/` 不会被修改。
- `--install-deps` 可让安装器在替换前执行 `python -m pip install -r requirements.txt`；默认不会自动修改环境。

安装完成后，在 DSH 中用 `/ppt-sprint-20` 或原有触发词调用。开发者也可以把 `skills/ppt-sprint-20` 以 DSH 支持的技能目录方式加载，但不要覆盖自己的数据目录。

## 仓库结构

```text
dsh-ppt-sprint-20/
├── README.md / LICENSE / CHANGELOG.md / package.json
├── requirements.txt
├── docs/
│   ├── CONTRIBUTING.md
│   ├── PLATFORMS.md
│   ├── refactor-v2-spec.md
│   ├── case-study-20261231.md
│   └── verification.md
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/validate.yml
├── scripts/
│   ├── install.py / install.sh
│   ├── validate_skill.py / validate.sh
├── tests/test_repo.py
└── skills/ppt-sprint-20/
    ├── SKILL.md / README.md / LICENSE / CHANGELOG.md
    ├── references/   工作流、审美基线、改版、媒体、证据、子 agent、模板原生路径与 QA
    ├── scripts/      scaffold / plan / verify / audit_deck / inspect_template 与 HTML 渲染导出工具
    ├── templates/    项目文件模板（brief、qa/review、revision、HTML/CSS starter）
    └── tests/        离线工具测试
```

## 快速使用

在 DSH 会话里明确说“帮我按这份模板做一份 8 页技术汇报，只要 PPTX”，或调用 `/ppt-sprint-20`。

```bash
# 假设已安装依赖，以下为仓库内技能路径
SKILL=skills/ppt-sprint-20

# 新建套模板 / 原生可编辑项目
python "$SKILL/scripts/scaffold.py" --dir ./my-deck --slug deck \
  --track native --template template.pptx --deliverables pptx

# 解析模板
python "$SKILL/scripts/inspect_template.py" --template template.pptx \
  --out ./my-deck/template-audit.md

# 从零设计 / 图版 PPTX 路径
python "$SKILL/scripts/scaffold.py" --dir ./my-deck --slug deck \
  --track html --deliverables pptx

# 只有用户给了截止时间才记录软预算
python "$SKILL/scripts/plan.py" start --dir ./my-deck --budget-minutes 90

# 交付前契约校验
python "$SKILL/scripts/verify.py" --project ./my-deck
```

`--deliverables` 支持 `pptx,pdf,html,readme` 的任意子集，默认 `pptx`。Windows 把 `python` 换成你的 Python 启动器（如 `py -3`）；路径分隔符由 `pathlib`/参数处理。

## 验证

在仓库根目录执行：

```bash
python scripts/validate_skill.py --root . --standard-repo --portable
python -m unittest discover -s tests -v
python -m unittest discover -s skills/ppt-sprint-20/tests -v
```

第一条检查标准仓库结构与 Linux/Windows 可移植性；第二条验证安装器、备份与仓库契约；第三条是技能工具测试，需要先安装 `requirements.txt`。

CI 在 Ubuntu 与 Windows、Python 3.10 与 3.12 上运行同一组命令。2026-12-28 已在 GitHub Actions 实跑，4 个矩阵任务全部通过（run 52215829613）；之后改动以最新 Actions 结果为准。HTML 路径的 Electron 实际渲染与本轮 PowerPoint 打开未在本仓库自动化测试中验证。详见 [docs/PLATFORMS.md](docs/PLATFORMS.md)。

## 历史与参考

- 技能根 README、设计依据、验证记录：见 [skills/ppt-sprint-20/README.md](skills/ppt-sprint-20/README.md)、[docs/refactor-v2-spec.md](docs/refactor-v2-spec.md)、[docs/verification.md](docs/verification.md)。
- 贡献流程与检查清单：见 [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)。
- 技能变更：见 [skills/ppt-sprint-20/CHANGELOG.md](skills/ppt-sprint-20/CHANGELOG.md)；仓库级变更见 [CHANGELOG.md](CHANGELOG.md)。

## 许可

MIT。见 [LICENSE](LICENSE)。
