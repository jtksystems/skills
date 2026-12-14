# Canonical Business Repository Schema

## Table of Contents
1. [File Contract](#1-file-contract)
2. [Fresh Repo vs. Existing Repo Behavior](#2-fresh-repo-vs-existing-repo-behavior)
3. [AGENTS.md Seamless Integration & Contradiction Rules](#3-agentsmd-seamless-integration--contradiction-rules)
4. [Sync Payload JSON Format](#4-sync-payload-json-format)

---

## 1. File Contract

Every business repository managed by `/direction` and `/funnel` uses this standardized canonical layout:

| File | Primary Owner | Contents |
|---|---|---|
| `BUSINESS.md` | `/direction` | Executive single-entry business canon: Core Seven summary, Industry `/30` verdict, founder budget & time constraints (*work with what you've got*), current proof stage (`zero_proof` or `verified`), and pointers to all canonical docs. |
| `ICP.md` | `/direction` | Tier-locked Ideal Customer Profile: `2–5` firmographic/demographic traits (`80%` rule), operational readiness disqualifiers (`No DFY for channel-beginners`), Tier-Locked PCO Matrix, 30-Problem Frequency Table (`x/10`), and Verbatim Language Bank. |
| `STRATEGY.md` | `/direction` | Cold-traffic front-end offer, Must-Buy tier, Five Value Drivers + Pure Dollar ROI table, Offer Part A (`/40`) & Part B (`/20`) scorecards, Unit Economics Cash Collection Multiple (`___X`), Big Idea (`/50`), Workhorse & Niche Messaging Angles (`/25`), 4-Tier Proof Audit (`/20`), and **Zero-Proof Sprint Plan** (when active). |
| `FUNNEL.md` | `/funnel` | Budget-aware two-stage funnel blueprint: **Initial (Bootstrap) Funnel** vs. **Target (Scale) Funnel**, numeric Graduation Triggers, Congruency Trifecta, Phases 1–5 specs, and KPI benchmarks. |
| `FUNNEL_ASSETS.md` | `/funnel` | Optional split doc for landing page copy, VSL/No-VSL outlines, email/SMS drips, visual frames, and 4-Path Pre-Traffic QA checklist (keeps `FUNNEL.md` scannable). |
| `SALES_SCRIPT.md` | `/funnel` | Optional standalone Strategy Session Script (discovery, pitch, objection matrix). |
| `SALES_SCRIPT_MEMORIZATION.md` | `/funnel` | Optional clean spoken-word drill copy of the sales script (zero commentary). |
| `RULES.md` | `/direction` + `/funnel` | Hard operating guardrails: cash/monthly budget caps, guarantee hygiene (no ranges, no uncontrolled outcomes, no work-for-free), ICP disqualifiers, `+20%` price-raise triggers, kill/pivot rules, and Initial → Target graduation rules. |
| `AGENTS.md` | Shared | Lean context router (`<= ~1,000` tokens, `writing-for-agents` style). Splits docs into **Always Read First** (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `RULES.md`) and **Load On-Demand Only** (`FUNNEL.md`, `FUNNEL_ASSETS.md`, `SALES_SCRIPT*.md`, `.direction/*.json`) so sessions never burn ~20k+ tokens preloading irrelevant docs. |
| `CLAUDE.md` | Shared | Minimal pointer containing only `@AGENTS.md` so Claude Code loads `AGENTS.md` without duplicating rules. Never overwrites an existing user-authored `CLAUDE.md`. |
| `.direction/handoff.json` | `/direction` → `/funnel` | Strict machine-validated handoff payload enforcing score, budget, and proof gates. |
| `.direction/candidates.json` | `/direction` | Comparative multi-business scorecard (populated in deep-exploration mode). |
| `.direction/verification-log.md` | `/direction` | Cited deep-research sources, verbatim review/forum evidence, and adversarial red-team challenge log. |

---

## 2. Fresh Repo vs. Existing Repo Behavior

### Fresh Repository (New Business or New Repo Requested)
- Create all canonical files owned by the active skill (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `RULES.md`, `AGENTS.md`, `CLAUDE.md` containing `@AGENTS.md`, and `.direction/` artifacts for `/direction`; add `FUNNEL.md`, optional split asset/script docs, and append funnel rules to `RULES.md` for `/funnel`).
- Keep `AGENTS.md` lean (`<= ~1,000` tokens) using the two-tier **Context Loading Policy**: **Always Read First** (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `RULES.md`) vs. **Load On-Demand Only** (task-routed table for `FUNNEL.md`, `FUNNEL_ASSETS.md`, `SALES_SCRIPT*.md`, `.direction/macro-sync.json`, and archive-only `.direction/handoff.json`).
- Use clean YAML frontmatter (`name`, `domain`, `last_updated`, `schema: business-canon/v1`) so documents are immediately indexable.

### Existing Repository (e.g. `/home/james/Business`)
- **Preserve existing YAML frontmatter:** Keep all existing frontmatter keys (`track`, `engagement`, `confidence`, `author`, `paraphrases`, etc.) and update only `last_updated` (plus `title` if the direction pivoted).
- **Archive on pivot/scrap:** Before replacing an existing `STRATEGY.md` or `BUSINESS.md` after a `PIVOT` or `SCRAP` verdict, copy the old versions to `archives/<YYYY-MM-DD>-superseded-direction/` so history is never lost.
- **Never touch unrelated repo files:** Leave `goals.md`, `model/`, `clients/`, `design-system/`, `knowledge/`, and existing operational directories untouched.

---

## 3. `AGENTS.md` Seamless Integration & Contradiction Rules

Existing `AGENTS.md` files often carry critical user instructions:
- Heuristics and rules for working inside the repository (e.g., git workflow, repo boundaries, folder conventions)
- Navigation points and context pointers to design systems, skills, or docs
- Communication rules for the agent (tone, formatting, approval gates)
- Scope-neutrality rules (e.g., when `AGENTS.md` also loads inside nested client repositories via parent traversal)

**Non-negotiable rules:**
1. **Never overwrite user-authored sections.**
2. **Audit for contradictions before editing.** Scan existing `AGENTS.md` for:
   - Stale strategy/offer/ICP summaries that contradict the new direction
   - Pricing, guarantee, or channel bans that conflict with the new `RULES.md`
   - Communication or formatting rules that conflict with `teach` mode or messaging specs
   - Scope-neutrality clauses that forbid naming the organisation inside root `AGENTS.md`
3. **Bring every contradiction to the user.** List the exact conflicting lines from `AGENTS.md` alongside the new canon and let the user decide which wins before modifying `AGENTS.md`.
4. **Seamless integration options:**
   - `integrate-block`: Insert (or update in place) a concise fenced pointer block (`<!-- business-canon:start -->` ... `<!-- business-canon:end -->`) that matches the existing file's tone and layout without altering any other line.
   - `skip-scope-neutral`: Leave `AGENTS.md` untouched (or only point to `BUSINESS.md` generically without naming the organisation) when `AGENTS.md` is intentionally scope-neutral.

---

## 4. Sync Payload JSON Format

Pass a JSON file to `scripts/sync_business_repo.py apply --payload <file.json>`:

```json
{
  "date": "2026-12-07",
  "business_name": "Example Venture",
  "files": {
    "BUSINESS.md": "# Business Canon\n...",
    "ICP.md": "# Ideal Customer Profile\n...",
    "STRATEGY.md": "# Business Strategy\n...",
    "RULES.md": "# Operating Rules\n..."
  },
  "agents_pointer_block": "## Context Loading Policy\n\n### Always Read First\n- [BUSINESS.md](BUSINESS.md) — Executive summary, Core Seven, budget, and proof stage.\n- [ICP.md](ICP.md) — Tier-locked buyer profile, disqualifiers, and verbatim language.\n- [STRATEGY.md](STRATEGY.md) — Offer, unit economics, Big Idea, messaging, and proof plan.\n- [RULES.md](RULES.md) — Hard operating guardrails and compliance rules.\n\n### Load On-Demand Only (Do Not Preload)\nRead [FUNNEL.md](FUNNEL.md), [FUNNEL_ASSETS.md](FUNNEL_ASSETS.md), [SALES_SCRIPT.md](SALES_SCRIPT.md), [SALES_SCRIPT_MEMORIZATION.md](SALES_SCRIPT_MEMORIZATION.md), and [.direction/macro-sync.json](.direction/macro-sync.json) only when the task directly touches that area. Skip [.direction/handoff.json](.direction/handoff.json) in normal work."
}
```
