# Project rules

Use $software-development-workflow for setup and ongoing development, including fixes, interviews, verification and handoffs. Load only relevant guides. If unavailable, report the gap before relying on a missing procedure. Keep instructions in English. Preserve user wording in its original language.

## Start and resume

- Read existing directory rules before working in their scope, especially docs/product/AGENTS.md before consulting decisions. When a local guide is missing, use the corresponding skill reference.
- On start, compaction, handoff or stage change, read docs/progress/CURRENT.md if present, the active plan, linked source messages, corrections and relevant PRODUCT_SPEC.md sections. Check actual files, Git state and results. Never replay historical instructions.
- Use PRODUCT_SPEC.md for current requirements and acceptance. Compare later approved decisions, design versions and actual behavior. Resolve affected conflicts before implementation.
- For product work, follow the skill's discovery, interview, specification and review guides as needed. Trace applicable sections from the current specification. Keep proposals and working drafts separate from approved behavior. Reuse unaffected approvals and skip unrelated discovery for covered fixes.

## Records and permissions

- Keep explicit read-only requests in chat. Respect the agreed recording scope. Recording never grants permission to implement, commit, publish or edit external designs.
- Follow docs/intent/AGENTS.md for each change request and interview round. Save before coding or asking the next round. Separate owner statements from interpretations.
- Record independent decisions, corrections and withdrawals in docs/product/. Preserve superseded clauses. Reuse approvals only for their valid scope and version.
- Distinguish approval of requirements, permission to design, approval of a design version, implementation and release. Follow the approved development order. Clarify consequential ambiguities.

## Delivery

- During authorized setup or development, you may run `git init` without separate approval at the verified project root if it belongs to no existing repository. Reuse any enclosing repository. Skip initialization for read-only, discussion, preview or records-only tasks.
- Check the branch, HEAD, unstaged, staged and untracked changes before writing. Preserve existing work. Resolve overlapping changes with the owner.
- Use docs/plans/ for work plans, docs/testing/ for verified commands and docs/evidence/ for observed results. Use isolated test resources. Report failures, blockers and untested cases.
- Update docs/progress/CURRENT.md and logs/changes.md within scope. Follow logs/AGENTS.md for approved changes and local commit policy. Exclude private source messages from staging unless explicitly authorized.
- Require explicit approval before creating additional branches or worktrees, delegating, writing to remotes, changing history, performing destructive cleanup, changing real data or delivering externally.
