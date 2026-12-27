# Software Development Workflow

[English](README.md) · [技能主流程](software-development-workflow/SKILL.md) · [项目模板](software-development-workflow/assets/templates/) · [变更记录](logs/changes.md)

这是一个帮助 Codex 跨会话开发软件的技能。它保存代码修改请求和每轮访谈回答，追踪哪些决定仍然有效，并把已批准的需求关联到设计、代码和验证结果。

**项目初始化和日常开发都使用这个技能。** 项目内的英文 `AGENTS.md` 规定何时使用技能，技能提供各阶段的具体流程。默认允许 Codex 自动选择，也可以用 `$software-development-workflow` 明确调用。

## 快速开始

1. 将仓库中的 [software-development-workflow](software-development-workflow/) 整个目录复制到 `$CODEX_HOME/skills/`。如果没有设置 `CODEX_HOME`，安装后应能找到 `~/.codex/skills/software-development-workflow/SKILL.md`。
2. 在 Codex 中打开目标项目。如果技能列表尚未刷新，重新启动 Codex。
3. 建议先只读预览，尤其是接管已有项目时。

> 使用 $software-development-workflow 检查当前项目。列出建议新增的规则和记录位置、可以沿用的文件以及潜在冲突。仅在聊天中预览。

确认目录方案后，说明允许写入的范围。

> 按刚才确认的方案建立规则。修改请求和访谈原件只保存在本地。每轮回答后先保存，再提下一轮问题，同时维护决策和进度。不要修改代码或 Git 历史。

**升级已有安装时**，先备份并比对自定义内容。升级技能不会改写已有项目。项目如果已有进度入口，可以继续沿用，也可以确认迁移方案后改用 `docs/progress/CURRENT.md`。

## 一项需求如何跨会话延续

例如，你希望搜索标题和正文时忽略大小写。访谈时你先排除归档笔记，后来又决定允许搜索归档笔记，但开关默认关闭。

- 初始请求和访谈回答继续保留。新决定只修订归档范围，并与原决定双向关联。
- 进度文档保留标题和正文的搜索范围，写明开关的默认状态以及还未回答的问题。
- 下次继续时，Codex 会对照后续修订、已批准的产品规格和 Git 实际状态，核实进度后再推进。

| 需要查找的内容 | 项目内默认位置 | 记录方式 |
|---|---|---|
| 用户最初的修改要求 | `docs/intent/prompts/` | 每条修改消息一份 [PRM 请求记录](software-development-workflow/assets/templates/docs/intent/prompt.md)，一次请求可以对应多次提交 |
| 访谈问题与回答 | `docs/intent/interviews/` | [每轮一份文件](software-development-workflow/assets/templates/docs/intent/round.md)，保留问题、选项、原答和未决项 |
| 决策与审批 | `docs/product/` | 每个独立决定一份 [DEC 决策记录](software-development-workflow/assets/templates/docs/product/decision.md)，修订时双向关联 |
| 当前产品要求 | `PRODUCT_SPEC.md` | 已批准的行为、排除项和验收标准 |
| 实施与验证 | `docs/plans/`、`docs/evidence/`、`logs/changes.md` | 计划、实测结果、限制和可以独立回退的变更 |
| 下次继续的位置 | `docs/progress/CURRENT.md` | 一份[简短交接](software-development-workflow/assets/templates/docs/progress/CURRENT.md)，写明当前任务、审批边界和下一步 |

同一条回复既回答访谈又提出代码修改要求时，完整原文只保存在 PRM 文件中，访谈轮次引用该记录。详见[记录规则](software-development-workflow/references/records.md)和[恢复流程](software-development-workflow/references/recovery.md)。

## 日常调用示例

- **需求访谈**　使用 `$software-development-workflow` 确认日期筛选需求。保留原排序，逐轮记录回答，批准前不改代码。
- **设计核对**　使用 `$software-development-workflow` 对照获批的 Figma 版本检查实际界面。只报告差异，保持设计和代码不变。
- **重构规划**　使用 `$software-development-workflow` 规划存储模块迁移。保留存量数据和外部接口，列出回归测试和回退步骤。
- **继续开发**　使用 `$software-development-workflow` 核对当前任务书、最新决定与 Git 状态，只在已有批准范围内继续。

### 权限与隐私

明确只读的任务只在聊天中完成。记录资料、编辑设计、实施、提交和对外发布分别核对授权。操作 Figma 还需要可用的工具和目标文件权限。

记录依赖技能实际运行并获得写入权限。安装技能不会启用后台监听。敏感内容应先脱敏，用户原件默认只在本地保存。写入私有内容前请核对 Git 忽略规则和文件夹同步范围，初始化助手不会修改 `.gitignore`。

## 可选命令行工具

脚本使用 Python 3.9+ 标准库，仓库检查另需 Git。从本仓库根目录执行，将 `PROJECT_ROOT` 替换为已存在的项目目录。如果从安装后的技能目录执行，去掉命令中的 `software-development-workflow/` 前缀。

先预览七份英文规则文件，此命令不会写入文件。

```sh
python software-development-workflow/scripts/init_project.py PROJECT_ROOT
```

下面的命令只创建根目录和决策目录中缺失的规则文件。去掉 `--only AGENTS.md docs/product/AGENTS.md` 可应用全部七份规则。已有文件保留，差异由项目负责人核对。助手不会创建业务记录或初始化 Git。

```sh
python software-development-workflow/scripts/init_project.py PROJECT_ROOT --only AGENTS.md docs/product/AGENTS.md --apply
```

运行只读检查。

```sh
python software-development-workflow/scripts/check_records.py PROJECT_ROOT
python software-development-workflow/scripts/check_repo.py PROJECT_ROOT
python software-development-workflow/scripts/check_repo.py PROJECT_ROOT --staged
```

`check_records.py` 检查默认路径中可以识别的记录，包括未跟踪的本地记录，核对编号、日期、相对链接及按规定标记的双向修订。缺失目录会跳过，零错误不能证明没有漏记或进度仍然有效。`check_repo.py` 默认检查已跟踪文件的工作区版本，加 `--staged` 单独检查完整 Git 索引。详见[项目配置](software-development-workflow/references/project.md)和[检查范围](software-development-workflow/references/delivery.md)。

在完整源码仓库根目录运行 `python -m unittest discover -s tests -v` 可执行[隔离测试](tests/)。
