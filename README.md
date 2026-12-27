# Software Development Workflow

[简体中文](README.zh-CN.md) · [Skill instructions](software-development-workflow/SKILL.md) · [Templates](software-development-workflow/assets/templates/) · [Change history](logs/changes.md)

A Codex skill for keeping software projects consistent across conversations. It records change requests and interview answers, tracks which decisions still apply, and connects approved requirements to design, code and verification.

**Use it during setup and everyday development.** Project rules in English `AGENTS.md` files tell Codex when to use the skill. The skill provides the detailed procedures. Automatic selection is enabled. Mention `$software-development-workflow` to select it explicitly.

## Get started

1. Copy the [software-development-workflow](software-development-workflow/) folder into `$CODEX_HOME/skills/`. If `CODEX_HOME` is unset, the default installation path is `~/.codex/skills/software-development-workflow/SKILL.md`.
2. Open the target project in Codex. Restart Codex if the skill list has not refreshed.
3. Start with a read-only preview, especially in an existing repository.

> Use $software-development-workflow to inspect this project. Show which rules and record locations you would add, which existing ones you would reuse, and any conflicts. Keep the preview in chat.

Once you accept the proposed layout, specify what Codex may write.

> Apply the agreed rules. Keep change requests and interview answers local. Save each reply before asking the next round, update decisions and progress, and leave code and Git history untouched.

**Upgrading an existing installation?** Back it up and compare custom changes before replacing files. Updating the skill leaves existing projects untouched. If a project already has a handoff file, reuse it or agree on a migration to `docs/progress/CURRENT.md`.

## Follow a change across sessions

Suppose you ask for case-insensitive search across titles and notes. During the interview you exclude archived notes, then decide they should be searchable through an option that defaults to off.

- The original request and answers remain available. A new decision revises only the archive rule and links back to the earlier decision.
- The handoff keeps title and body search in scope, records the new default and lists any unanswered questions.
- When you resume, Codex checks the handoff against later corrections, the approved specification and actual Git state before continuing.

| What you need | Default project location | How it is recorded |
|---|---|---|
| Original change request | `docs/intent/prompts/` | One [PRM record](software-development-workflow/assets/templates/docs/intent/prompt.md) per change message, even if it leads to several commits |
| Questions and answers | `docs/intent/interviews/` | One [file per round](software-development-workflow/assets/templates/docs/intent/round.md), with the original choices, answers and open questions |
| Decisions and approvals | `docs/product/` | One [DEC record](software-development-workflow/assets/templates/docs/product/decision.md) per independent decision, with links in both directions for revisions |
| Current requirements | `PRODUCT_SPEC.md` | Approved behavior, exclusions and acceptance criteria |
| Implementation and evidence | `docs/plans/`, `docs/evidence/`, `logs/changes.md` | Plans, results, limitations and independently reversible changes |
| Resume point | `docs/progress/CURRENT.md` | A [short handoff](software-development-workflow/assets/templates/docs/progress/CURRENT.md) with active work, approval limits and the next action |

If one reply both answers a question and changes the code request, the round points to the full text in the PRM record. See [recording rules](software-development-workflow/references/records.md) and [recovery](software-development-workflow/references/recovery.md).

## Everyday prompts

- **Interview** — Use `$software-development-workflow` to clarify the date filter. Preserve the current sort order and record each round. Wait for approval before coding.
- **Design** — Use `$software-development-workflow` to review the approved Figma version against the implementation. Report differences without editing either.
- **Refactor** — Use `$software-development-workflow` to plan a storage migration. Preserve existing data and public interfaces. Include regression tests and rollback steps.
- **Resume** — Use `$software-development-workflow` to verify the active plan, latest decisions and Git state. Continue only within the existing approval.

### Permissions and privacy

Explicit read-only work stays in chat. Recording, editing a design, implementation, commits and publication have separate authorization scopes. Figma operations require connected tools and file permissions.

Recording depends on the skill running with permission to write. It installs no background listener. Redact sensitive details and keep original messages local by default. Check Git ignore rules and folder synchronization before saving private material. The setup helper leaves `.gitignore` unchanged.

## Optional command-line tools

The scripts use Python 3.9+ and the standard library. The repository checker also requires Git. Run from the repository root, replacing `PROJECT_ROOT` with an existing project directory. From the installed skill folder, omit the `software-development-workflow/` prefix.

Preview the seven English rule files without writing anything.

```sh
python software-development-workflow/scripts/init_project.py PROJECT_ROOT
```

To create only missing rules for the project root and the decisions directory, use the following command. Remove `--only AGENTS.md docs/product/AGENTS.md` to apply all seven. Existing files are kept for manual review. The helper creates no product records and does not initialize Git.

```sh
python software-development-workflow/scripts/init_project.py PROJECT_ROOT --only AGENTS.md docs/product/AGENTS.md --apply
```

Run the read-only checks.

```sh
python software-development-workflow/scripts/check_records.py PROJECT_ROOT
python software-development-workflow/scripts/check_repo.py PROJECT_ROOT
python software-development-workflow/scripts/check_repo.py PROJECT_ROOT --staged
```

`check_records.py` inspects recognized records at the default paths, including untracked ones. It checks IDs, dates, relative links and explicitly marked reciprocal revisions. Missing directories are skipped. A clean result cannot establish completeness or freshness. `check_repo.py` checks tracked working files or, with `--staged`, the full Git index. See [project setup](software-development-workflow/references/project.md) and [verification limits](software-development-workflow/references/delivery.md).

To run the [isolated tests](tests/) from a source checkout, use `python -m unittest discover -s tests -v`.
