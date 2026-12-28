# 贡献指南

欢迎改进 `ppt-sprint-20` 的工作流、模板、脚本与文档。请保持改动聚焦，不顺便重构无关项目；本仓库不包含用户个人数据或具体演示项目交付物。

## 分支与 Pull Request

1. 从 `main` 建功能分支，例如 `feat/visual-audit`、`fix/install-backup`、`docs/platforms`。
2. 完成改动，同步更新测试、CHANGELOG 与受影响的文档。
3. 推送后向 `main` 提交 Pull Request，按 `.github/PULL_REQUEST_TEMPLATE.md` 说明动机、改动、实际验证与未验证项。
4. 等待 Ubuntu 与 Windows、Python 3.10 与 3.12 的 `validate` CI 全部通过并完成评审，再 squash merge。
5. 合并后删除功能分支。

提交信息建议使用 Conventional Commits，例如 `fix(plan): keep budget optional`、`docs(readme): add Windows install path`。

## 本地验证

在仓库根目录执行（Linux 通常用 `python3`，Windows 用 `python`；先安装依赖）：

```bash
python -m pip install -r requirements.txt
python scripts/validate_skill.py --root . --standard-repo --portable
python -m unittest discover -s tests -v
python -m unittest discover -s skills/ppt-sprint-20/tests -v
```

不安装第三方依赖时，仍可运行标准库校验和仓库测试，但工具测试需要 `python-pptx`、`pypdf`、`Pillow`；缺失时明确记为未运行。

安装、重装与备份（临时目标根目录）：

```bash
python scripts/install.py --target-root /tmp/ppt-skills-test
python scripts/install.py --target-root /tmp/ppt-skills-test
```

Windows 上把 `/tmp/ppt-skills-test` 换成 `%TEMP%` 下的临时目录，命令本身不变；脚本会移动旧版本到带时间戳的备份目录并保留现有安装失败前的状态。测试结束后自行清理临时目录。

## 质量标准

- 保持 `ppt-sprint-20` 的质量优先、时间自适应、默认只交付用户要求格式（默认 `.pptx`）和模板不可擅换规则；不要重新引入 20 分钟硬限时或四件套默认交付。
- 不伪造事实、来源、运行结果或渲染验收；自动化测试通过不等同于真实 PowerPoint / Electron 渲染已验证。
- 校验器、安装器与测试使用 Python 3.10+ 标准库，在 Linux 与 Windows 均可运行；Bash 仅作可选包装，不作为 CI 或安装入口的唯一依赖。
- 改动 skills/ppt-sprint-20 的脚本时补充对应测试，并确认模板原生路径与 HTML 路径各自的限制仍被诚实说明。
- 设计改动遵守“一页一个判断、细节进备注、正文不靠缩小字号硬塞”的质量取向。
- 隐私：不提交用户画像、密钥、cookies、内部日志、未授权的客户材料或具体项目交付物。

## 检查清单

- [ ] 只改与目标相关的文件
- [ ] `python scripts/validate_skill.py --root . --standard-repo --portable` 通过
- [ ] `python -m unittest discover -s tests -v` 通过
- [ ] `python -m unittest discover -s skills/ppt-sprint-20/tests -v` 通过（依赖已安装时）
- [ ] 修改安装器时验证首次安装、重复安装、备份及个人数据隔离
- [ ] README 与 PLATFORMS.md 中的命令与实现一致，未验证项明确标注
- [ ] CI 在 Linux/Windows 的实际状态被记录，未运行不写“已通过”
