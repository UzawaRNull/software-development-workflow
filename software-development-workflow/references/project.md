# 项目初始化与已有项目接管

## 首次配置

1. 核对当前项目的规则、目录、开发顺序、技术栈、实际命令和不可更改的行为。新项目先明确目标、平台和预期交付。已有项目按真实路径映射，保留现行命名、编号、批准依据和原有入口。只读审查仅给出差异。
2. 在聊天中展示会新增或调整的路径与职责。分别确定记录写入范围、原件保存及共享策略、实现与本地提交约定。已明确授权的事项直接复用。若持续记录获准，将约定写入根规则，标明包括代码修改请求、访谈、决定和进度的哪些部分，并保留明确只读例外。默认将原件留在本地，检查忽略规则，必要时经授权排除 `docs/intent/prompts/` 和 `docs/intent/interviews/`，不要取消已有跟踪。
3. 采用下表中必要的规则和模板。所有项目 AGENTS.md 用精简英文，专属规则按目录维护。根规则明确要求日常工作继续使用 $software-development-workflow，并在访问对应目录前读取本地规则。不能假设从根目录启动会加载所有子目录规则。资料使用项目相对路径，专用命令与环境只写入当前项目。
4. 写入后核对实际路径、规则冲突、记录权限、下一步和链接。使用[恢复流程](recovery.md)建立短入口。验证后交接，说明尚未检查的工具和功能。升级时只合并已批准的差异，保留用户定制、历史材料和有效决定。

例如，已批准本地持续记录的项目，可按实际范围把以下英文写入根规则。只有存在相应授权时才加入，已有规则保持原有边界。

```md
The owner permits local records of change requests, interview rounds,
decisions and progress. Save them before continuing dependent work.
Keep original messages local. Honor explicit read-only instructions.
This permission covers records only.
```

## 本地 Git 初始化

获准配置或开发项目时，先在已核实的项目根检查 Git 状态。已有仓库或工作树（包括上级目录的仓库）直接沿用。仅在确认项目不属于任何仓库时自动执行 `git init`，无需另行授权。沿用 Git 默认初始分支名，初始化后复核仓库根和状态。只读、讨论、预览或仅获准记录时不初始化。权限错误等检查失败不能视为仓库不存在。

新建额外分支或工作树（worktree）须事先取得明确授权。初始化不包含暂存、提交或推送权限。

## 路径与职责

| 默认目标 | 用途 |
|---|---|
| [AGENTS.md](../assets/templates/AGENTS.md) | 英文全局要求、技能入口和审批边界。项目配置落在此处。 |
| [PRODUCT_SPEC.md](../assets/templates/PRODUCT_SPEC.md) | 现行产品行为、范围、开发顺序和可验证验收条件。 |
| docs/requirements/（按需） | 按[产品文档](product-spec.md)存放独立草案、场景、模块及验收分卷、覆盖核对和评审资料。以现行规格为正式入口，标出有效版本。 |
| [docs/README.md](../assets/templates/docs/README.md)、[docs/agents/project-profile.md](../assets/templates/docs/agents/project-profile.md) | 实际文档入口与生效状态、工具版本和核实过的命令。 |
| [docs/intent/](../assets/templates/docs/intent/AGENTS.md) | prompts/ 按消息记代码修改请求，interviews/ 按轮次记访谈，详见[记录](records.md)。 |
| [docs/product/](../assets/templates/docs/product/AGENTS.md) | 独立决定、批准、修订与撤回。直接按日和标题检索，不建索引和子目录。 |
| docs/design/、docs/architecture/ | 设计版本、交互、组件规范，以及模块、数据、接口与技术决策。 |
| [docs/plans/](../assets/templates/docs/plans/AGENTS.md)、[docs/progress/](../assets/templates/docs/progress/AGENTS.md) | 任务书、分阶段交接和唯一短入口 `CURRENT.md`。已有等效入口沿用。 |
| docs/testing/、[docs/evidence/](../assets/templates/docs/evidence/AGENTS.md) | 验证方法与环境、实测报告和脱敏证据。 |
| [logs/](../assets/templates/logs/AGENTS.md) | changes.md 记录可回退的变更。构建、运行等原始输出保留本地。 |
| scripts/、源码与测试 | 尊重框架原生目录和工具。必要时按检查、构建、测试、发布拆分脚本。独立测试程序不可成为生产依赖。 |

根 README 面向使用者。按需补充问题、迁移或发布文档。若设计、源码、脚本等有专门约束，再在对应目录增加英文 AGENTS.md。除规则文件外，只为真实内容建立资料。按需使用技能模板，替换所有占位符，删除无关行，校正链接。不要在每个项目复制整套技能。迁移前核对路径变更对构建、自动化和链接的影响及回退方案。

当用户只在探索产品时，先按[产品探索](product-discovery.md)在聊天中推进。进入项目配置后再按授权选择记录和文档位置。接管已有项目时核对原有 PRD、当前草案和生效条款，仅在确有需要且获准时调整目录或编号。

## 可选的规则初始化助手

从本技能目录执行，参数为已核实且存在的项目根。仅用于上表中的默认路径，已有其他布局时手工适配。

```sh
python scripts/init_project.py PROJECT_ROOT
python scripts/init_project.py PROJECT_ROOT --only AGENTS.md docs/product/AGENTS.md
python scripts/init_project.py PROJECT_ROOT --only AGENTS.md docs/product/AGENTS.md --apply
```

[助手](../scripts/init_project.py)默认预览 7 份规则，`--only` 选择子集，`--apply` 才在授权范围内创建。KEEP 表示已有文件，逐条审阅后合并所需规则。它不改 Git、配置、忽略规则或任务资料。退出码 0 表示完成，2 表示受阻。中断时检查已创建文件再重试。没有 Python 也可以使用模板人工完成。
