# Software Development Workflow

[English](README.md)

一个中文 Codex Skill，用问答厘清软件需求，关联已批准的 Figma 设计、实现和验收。支持从零开发，也可以接管已有项目、局部重构或只做某一阶段。

## 安装

复制仓库中的 [software-development-workflow](software-development-workflow/) 整个子目录到 `$CODEX_HOME/skills/`。未设置 CODEX_HOME 时使用 `~/.codex/skills/`。目标应为 `~/.codex/skills/software-development-workflow/SKILL.md`。已有同名目录时先核对差异。若列表尚未刷新，重启 Codex 后在项目中调用。

## 开始使用

在 Codex 中任选一条请求。

- `使用 $software-development-workflow，我想做一个离线笔记软件。先通过问答梳理需求，批准前只讨论。`
- `使用 $software-development-workflow，先只读分析当前项目。重构搜索模块，保留外部接口和历史数据，先给我方案。`
- `使用 $software-development-workflow，根据已批准的需求规划 Figma 设计。先确认目标文件，设计稿批准前不要编码。`
- `使用 $software-development-workflow，核对当前进度、有效批准与 Git 状态，从上次中断处继续。`

完整流程依次确认产品需求、涉及界面时的设计版本、实施计划。已有批准可复用，变更仅重审受影响部分。Figma 实际读写需要相应插件、账号和文件权限，安装本 Skill 不会创建文件或授予访问权。

## 目录与检查

[主流程](software-development-workflow/SKILL.md) 按任务加载 [专项流程](software-development-workflow/references/)。[项目模板](software-development-workflow/assets/templates/) 在实际有内容时按需采用。六个核心文件覆盖工作约束、需求、文档索引、项目资料、进度和变更记录。现有项目保留原有布局。

[仓库检查器](software-development-workflow/scripts/check_repo.py) 使用 Python 3.9+ 标准库和 Git，在本地检查跟踪文件中的常见敏感内容、生成物、失效相对链接和重复需求定义。它不验证 Figma 权限，不覆盖所有敏感信息。适用范围和退出码见 [实施与验证](software-development-workflow/references/delivery.md)。

在本仓库根目录运行以下命令，检查当前工作区、完整索引并执行隔离测试。检查其他项目时将前两行的点号换成目标项目根目录。

```sh
python software-development-workflow/scripts/check_repo.py .
python software-development-workflow/scripts/check_repo.py . --staged
python -m unittest discover -s tests -v
```
