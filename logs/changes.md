# 变更记录

## CHG-20261216-02 — 提供双语 README 并统一英文显示名

- 日期 2026-12-16，基线 1f262ea3f4433d0743da8eb3f6ce35aaca6dc066。
- README.md 提供英文安装与使用说明，README.zh-CN.md 保留中文正文。两份文档互相链接，方便读者切换语言。
- software-development-workflow/SKILL.md 与 software-development-workflow/agents/openai.yaml 使用 Software Development Workflow 作为标题和显示名。保留原调用名与工作流。同步更新 logs/changes.md。
- 验证通过。中英文链接和中文正文比对、元数据与安装副本校验、工作区和索引检查、6 项隔离测试均通过。未在新会话中检查显示效果。本次为文档和名称变更，无单独产品需求或验收编号。

## CHG-20261216-01 — 创建软件开发工作流 Skill

- 日期 2026-12-16，基线 Initial change。
- 需求为 V2 项目目录、需求访谈、Figma 审批、开发验收、接管与重构。独立仓库首次交付，无既有项目需求或用例编号。
- 新增 software-development-workflow/SKILL.md、agents/openai.yaml、references/ 的五份流程、assets/templates/ 的八份项目模板与 scripts/check_repo.py，路径均相对于技能目录。仓库根目录另含 README.md、.gitattributes、.gitignore、tests/test_check_repo.py 和 logs/changes.md。
- 让项目保留自身约束，复用已批准的阶段与现有目录。提供只读检查器，分别核对工作区与 Git 索引。
- Codex 结构校验、界面配置和内部链接检查通过。安装副本 16 份文件 SHA-256 一致。六项隔离测试通过，覆盖工作区与索引差异、相对链接、编号重复、脱敏、产物及临时文件、非根目录。工作区和索引检查通过。未实测新会话调度或真实 Figma 写入。
