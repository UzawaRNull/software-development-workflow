# 项目目录与恢复

## 按需采用 V2 目录

下表链接指向技能内的模板。先读已有同类文件，结合项目规则选用内容，替换所有花括号占位符，删除无关段落。新文件在实际有内容且写入获批时逐份建立。已有同类资料用索引引用，避免重复维护。项目内链接使用相对路径。

| 目标路径与模板 | 唯一职责 |
|---|---|
| [AGENTS.md](../assets/templates/AGENTS.md) | 行为边界、审批、文件与 Git 规则 |
| [PRODUCT_SPEC.md](../assets/templates/PRODUCT_SPEC.md) | 当前产品行为、范围、验收标准和待决策事项 |
| [docs/README.md](../assets/templates/docs/README.md) | 文档索引、状态、替代关系 |
| [docs/agents/project-profile.md](../assets/templates/docs/agents/project-profile.md) | 真实命令、路径、术语和禁止操作，服从 AGENTS.md |
| [docs/progress/current-status.md](../assets/templates/docs/progress/current-status.md) | 最近进度、批准依据、阻塞和下一步 |
| [logs/changes.md](../assets/templates/logs/changes.md) | 纳入版本管理的变更记录 |

根目录 README.md 面向使用者。依框架管理配置、构建文件和许可证。名称优先沿用项目约定，普通目录默认英文小写、连字符分词。日期用 YYYYMMDD，文档默认中文。

- 原始场景与访谈摘要放 docs/intent/。重要产品及技术选择放 docs/decisions/NNNN-topic.md，按现有最大编号递增，记录背景、备选、理由、影响、批准人与日期和被替代项。保留原有 docs/product/ 等映射。
- 设计相关内容统一在 docs/design/，参见 [设计流程](figma.md)。docs/architecture/ 放架构和接口，docs/plans/ 放范围、步骤及测试编号。大型重构另用 docs/refactoring/ 保存映射与迁移证据索引。
- docs/testing/ 放方法和环境，docs/evidence/ 放脱敏报告，docs/releases/ 放分版本说明。安全边界复杂时维护 docs/security-model.md。
- 按框架选择源码与测试布局。Android 优先 app/src/main、test、androidTest，资源跟随 res。Rust 优先 src/ 与 tests/。多应用项目按已有应用和共享包拆分。独立 assets/、locales/、test-apps/ 只在有对应内容时建立，生产代码不得依赖测试应用。
- 优先原生构建工具，必要时用 scripts/checks、build、test、release 各自存放对应脚本，GitHub 自动化使用 .github/workflows/。日志按用途放 logs/build、device、runtime 等子目录。临时产物用框架输出目录，按需导出到 artifacts/。只跟踪变更记录和经选择的脱敏证据，原始日志、凭据、机器路径、安装包与缓存保持本地。

## 接管与恢复

从索引区别 Canonical（当前依据）、Accepted（已批准的有效决策）、Draft（草案）、Superseded（已替代）、Historical（历史）、Generated（生成物）、Reference（参考）。核对实际路径、测试对应提交和已批准版本。项目规范与进度冲突时以现行规范界定目标，以仓库和验证结果说明实际状态，影响范围不清先询问。

先给出现状和缺口。默认渐进整理，保持已有目录，新增资料放到已有对应位置。需要迁移时预览旧路径、新路径、引用、构建、CI 和回退影响，获批后实施。只读模式仅在聊天提供映射。记录状态时标明下一次从哪一步继续，避免把生成记录、旧计划或历史截图误作当前批准。
