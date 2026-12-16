# Software Development Workflow

[简体中文](README.zh-CN.md)

A Codex skill that helps you turn a software idea into requirements, review a Figma design, plan the work, and verify the implementation. You can also use it for a single task, such as reviewing a refactoring plan or resuming an existing project.

The skill instructions and templates are written in Simplified Chinese. You can ask Codex to work in English.

## Install

1. Copy the entire [software-development-workflow](software-development-workflow/) directory into `$CODEX_HOME/skills/`. If `CODEX_HOME` is unset, use `~/.codex/skills/`. If the destination already exists, compare the two copies before replacing files.
2. Check that `software-development-workflow/SKILL.md` sits directly under your skills directory.
3. Open your project in Codex. If the skill does not appear, restart Codex.

## Try it

**Start a project**

> Use $software-development-workflow to help me plan an offline notes app. Interview me about the requirements. Keep the discussion in chat until I approve the scope.

**Plan a refactor**

> Use $software-development-workflow to review the search module without changing files. Propose a refactor that preserves the public API and existing data.

**Design a feature**

> Use $software-development-workflow to design the approved feature in Figma. Confirm the target file before editing it and wait for design approval before coding.

**Resume work**

> Use $software-development-workflow to check project notes, prior approvals, and Git status. Continue from the last verified step.

## How approvals work

For a full project, Codex asks you to approve the requirements, the design version for any UI changes, and the implementation plan. When the scope changes, it revisits only the affected decisions. Figma work requires a connected plugin and permission to access the target file.

The [main workflow](software-development-workflow/SKILL.md) loads [stage guides](software-development-workflow/references/) as needed. Existing projects keep their layout. The [templates](software-development-workflow/assets/templates/) cover project rules, requirements, a document index, development commands, progress, change history, plans, and verification reports.

## Check a repository

The optional [repository checker](software-development-workflow/scripts/check_repo.py) requires Git and Python 3.9 or later. It checks tracked files for common signs of exposed credentials, generated files, broken relative Markdown links, and duplicate requirement IDs. It can miss sensitive data and does not verify Figma permissions. See the [verification guide](software-development-workflow/references/delivery.md) for its scope and exit codes.

Run these commands from the root of this repository. The first checks the working tree, the second checks the full Git index, and the third runs the isolated tests. To inspect another repository, replace the dot in the first two commands with its root path.

```sh
python software-development-workflow/scripts/check_repo.py .
python software-development-workflow/scripts/check_repo.py . --staged
python -m unittest discover -s tests -v
```
