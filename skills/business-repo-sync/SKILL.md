---
name: business-repo-sync
description: 'Scaffold or non-destructively update a canonical business repository with lean context-loading pointers in AGENTS.md and CLAUDE.md. Use at the publishing stage of /direction or /funnel, or when creating or syncing a standardized business repo.'
---

# Business Repo Sync

Publish the outputs of `/direction` and `/funnel` into a standardized, workspace-agnostic business repository with clean two-tier context loading in `AGENTS.md` (and `CLAUDE.md` pointing to `@AGENTS.md`).

Read [references/canonical-schema.md](references/canonical-schema.md) for the exact file contract and frontmatter rules.

## Workflow

### Step 1 — State-Check Target Repository
Run the deterministic inspector before writing any file:

```bash
python3 scripts/sync_business_repo.py inspect --repo <target-repo-path>
```

Check the JSON output:
- `repo_mode`: `fresh` (initialize new canonical files) or `existing` (non-destructive merge).
- `agents_md`: reports whether `AGENTS.md` exists, whether it carries user heuristics, navigation points, communication rules, or scope-neutrality clauses, and lists any detected `contradictions`.
- `existing_canon`: lists which canonical files already exist and whether they carry YAML frontmatter (such as search-index metadata).

If the user requested a brand-new repository from scratch, create the directory and initialize git first (`git init`) before running `inspect`.

### Step 2 — Resolve `AGENTS.md` Contradictions With the User (Hard Rule)
When `AGENTS.md` already exists:
1. Preserve every existing user heuristic, repo-working rule, navigation point, communication rule, and scope-neutrality clause. Never overwrite user-authored sections.
2. Read the existing `AGENTS.md` in full and compare it against the new business direction (`BUSINESS.md`, `STRATEGY.md`, `ICP.md`, `RULES.md`, `FUNNEL.md`).
3. If **any contradiction** exists — such as an outdated strategy note, conflicting offer/pricing/channel rule, conflicting communication tone, or a scope-neutral parent-traversal rule that forbids naming the organisation in `AGENTS.md` — **stop and present every contradiction clearly to the user** with a concrete resolution option before editing `AGENTS.md`.
4. Only after the user decides how to resolve contradictions, integrate the canonical pointers seamlessly (either updating/appending the fenced `<!-- business-canon:start -->` block or leaving `AGENTS.md` untouched and routing through `BUSINESS.md` when `AGENTS.md` is scope-neutral).

### Step 3 — Apply Canonical Repo Updates
Stage the generated Markdown content for the owned canonical files (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `RULES.md` from `/direction`; `FUNNEL.md` and `RULES.md` funnel triggers from `/funnel`), then run:

```bash
python3 scripts/sync_business_repo.py apply \
  --repo <target-repo-path> \
  --payload <path-to-sync-payload.json> \
  --agents-resolution <create|integrate-block|skip-scope-neutral> \
  [--archive-pivot] \
  [--confirm-contradictions-resolved]
```

Rules enforced by the script:
- Preserves existing YAML frontmatter on updated files (updating `last_updated` without dropping search-index fields).
- Writes a lean `AGENTS.md` context router (`<= ~1,000` tokens) with a two-tier **Context Loading Policy**: **Always Read First** (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `RULES.md`) and **Load On-Demand Only** (task-routed table for `FUNNEL.md`, `FUNNEL_ASSETS.md`, `SALES_SCRIPT*.md`, and archive-only `.direction/handoff.json`) so future sessions never burn ~20k+ tokens preloading irrelevant docs.
- On fresh repos (or when `CLAUDE.md` is absent and `AGENTS.md` is not skipped), creates `CLAUDE.md` containing only `@AGENTS.md` without overwriting any existing user `CLAUDE.md`.
- When pivoting or scrapping an old direction (`--archive-pivot`), copies the superseded `STRATEGY.md` / `BUSINESS.md` into `archives/<YYYY-MM-DD>-superseded-direction/` before writing the new direction.
- Refuses to modify an existing `AGENTS.md` if contradictions were detected and `--confirm-contradictions-resolved` is omitted.

### Step 4 — Optional External Workspace Mirror (Only If User Configured One)
Git in the target business repository is the canonical source of truth. Do **not** assume any specific external workspace tool.

If (and only if) the user asks to mirror canonical docs into an external workspace (e.g., Notion, Linear, Confluence, Google Docs, or another MCP-connected workspace):
- **Read-Before-Write:** Always read existing remote docs before pushing updates so manual edits made in the external UI are preserved and merged.
- **Update in Place:** Track remote IDs in a local sync manifest (e.g., `.direction/workspace-sync.json`) and update existing docs in place rather than creating duplicates.
- **Keep Codebases Separate:** Never commit canonical business files into an unrelated application codebase repository.

## Completion Criteria
Sync is complete only when:
1. `scripts/sync_business_repo.py apply` exited `0` with zero unhandled `AGENTS.md` contradictions.
2. Every existing user rule in `AGENTS.md` and YAML frontmatter in existing files remains intact.
3. All owned canonical files are written cleanly inside the target repo boundary (with `CLAUDE.md` pointing to `@AGENTS.md` on fresh repos).
4. If the user explicitly requested an external workspace mirror, that mirror succeeded without clobbering manual edits.
