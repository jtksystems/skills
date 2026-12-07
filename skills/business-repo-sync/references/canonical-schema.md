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
| `FUNNEL.md` | `/funnel` | Budget-aware two-stage funnel blueprint: **Initial (Bootstrap) Funnel** vs. **Target (Scale) Funnel**, numeric Graduation Triggers, Congruency Trifecta, Phases 1–5 specs, KPI benchmarks, and 4-Path End-to-End Pre-Traffic QA checklist. |
| `RULES.md` | `/direction` + `/funnel` | Hard operating guardrails: cash/monthly budget caps, guarantee hygiene (no ranges, no uncontrolled outcomes, no work-for-free), ICP disqualifiers, `+20%` price-raise triggers, kill/pivot rules, and Initial → Target graduation rules. |
| `AGENTS.md` | Shared | Lean context pointers (`writing-for-agents` style) telling any agent where the business canon lives. Never duplicates the body of the 5 files. |
| `.direction/handoff.json` | `/direction` → `/funnel` | Strict machine-validated handoff payload enforcing score, budget, and proof gates. |
| `.direction/candidates.json` | `/direction` | Comparative multi-business scorecard (populated in deep-exploration mode). |
| `.direction/verification-log.md` | `/direction` | Cited deep-research sources, verbatim review/forum evidence, and adversarial red-team challenge log. |

---

## 2. Fresh Repo vs. Existing Repo Behavior

### Fresh Repository (New Business or New Repo Requested)
- Create all canonical files owned by the active skill (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `RULES.md`, `AGENTS.md`, and `.direction/` artifacts for `/direction`; add `FUNNEL.md` and append funnel rules to `RULES.md` for `/funnel`).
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
  "agents_pointer_block": "## Business Canon\n\nRead [BUSINESS.md](BUSINESS.md) for current business direction, [ICP.md](ICP.md) for buyer profile and language, [STRATEGY.md](STRATEGY.md) for offer and economics, [FUNNEL.md](FUNNEL.md) for funnel architecture, and [RULES.md](RULES.md) for hard guardrails."
}
```
