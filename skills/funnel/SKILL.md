---
name: funnel
description: 'Design a budget-aware, two-stage end-to-end acquisition and sales funnel chained onto /direction. Use after /direction unlocks a verified handoff to build an Initial Bootstrap Funnel, a Target Scale Funnel, graduation triggers, copy specs, and pre-traffic QA (supports teach mode).'
---

# Funnel — Two-Stage Acquisition & Conversion Architecture

Transform a verified `/direction` handoff into an end-to-end 5-phase funnel (`Clicks → Calls → Shows → Closes → Conversions`) tailored to the verified Core Seven, real cash/time budget, and proof state — written to `FUNNEL.md` and `RULES.md` in the business repo and mirrored to Macro via Macro MCP.

**Canonical Rule — Work With What You've Got:** Confirm the user's real cash budget, monthly spend cap, weekly hours, and proof state before designing any funnel piece. When budget or proof constrains running the full paid-ads stack immediately, design **both** an **Initial (Bootstrap) Funnel** you can execute today *and* the **Target (Scale) Funnel** you are aiming for, connected by explicit numeric **Graduation Triggers**.

## Mode & Sub-Skill Routing

- **`teach` mode (optional):** If the user requests `teach` mode (or `/funnel teach`), invoke `ste100-teach` immediately. Keep every gate, check, and output identical; write all user-facing explanations in strict **ASD-STE100 Simplified Technical English**.

## Workflow

### Step 1 — Hard Entry Gate (Deterministic — Never Bypass)
Before doing any funnel design, validate the `/direction` handoff artifact:

```bash
python3 scripts/validate_handoff.py --handoff <target-repo>/.direction/handoff.json
```

- **Exit `0` (`PASS`):** Load the verified Core Seven, `founder_constraints`, `proof_state`, and `zero_proof_sprint_plan` from `handoff.json`.
- **Exit `1` (`REFUSED`):** **Stop immediately and refuse to build the funnel.** Report the exact failed checks from the script and direct the user back to `/direction` to fix the failing score, budget mismatch, or missing proof strategy.

**Completion criterion:** `scripts/validate_handoff.py` exits `0`.

### Step 2 — Budget, Proof & Channel Calibration ("Work With What You've Got")
Confirm with the user whether `cash_budget_upfront`, `monthly_spend_cap`, `weekly_hours`, `team_mode`, and `proof_state` from `handoff.json` are still current.

Read [references/bootstrap-to-scale.md](references/bootstrap-to-scale.md) and classify the starting tier:
- **Stage 1 Required (`bootstrap_initial`):** Active whenever `proof_state == "zero_proof"`, `team_mode == "solo_founder"`, or `monthly_spend_cap` cannot safely sustain cold paid ads + 3–90 day sales-cycle float.
- **Direct to Scale (`target_scale`):** Only when verified vertical proof exists, `monthly_spend_cap` funds paid acquisition + float comfortably, and booking/closing coverage is staffed.

**Completion criterion:** Active starting tier (`bootstrap_initial` vs. `target_scale`), primary initial traffic channel (`outreach`, `content`, `partnerships`, or `paid_ads`), and exact monthly tool/ad spend ceiling are confirmed.

### Step 3 — Architect Phases 1–5 (Initial Funnel + Target Funnel + Graduation Triggers)
Read [references/five-phase-blueprint.md](references/five-phase-blueprint.md) and design the complete funnel with zero generic filler — every headline, subheadline, FAQ, proof slot, email, and deck slide must pull directly from the verified `ICP.md` and `STRATEGY.md`.

Produce all 7 sections for `FUNNEL.md`:
1. **Budget & Proof Staging Summary:** Side-by-side comparison of **Initial Funnel (Now)** vs. **Target Funnel (Aiming For)** with itemized monthly cost proving `initial_monthly_cost <= monthly_spend_cap` and explicit numeric **Graduation Triggers** for every upgrade.
2. **The Congruency Trifecta & Perception = Reality Map:** Exact matching ICP callout, desired-result headline (7–10 words), mechanism subheadline (10–20 words), `0–15s` VSL hook, and explicit disclosure of timeline, quick wins, client requirements, and risk policy.
3. **Phase 1 — Clicks:** Traffic routing (`Paid Ads` vs. `Content` / `Outreach` / `Partnerships`), IG + Facebook Page (33%+ of Meta spend) + LinkedIn/X/YT setup specs, and Google Search hygiene (`firstlast.com`, review sites, FAQ clips).
4. **Phase 2 — Calls:**
   - Optional Funnel Opt-In Page decision (skip for senior ICPs or founder-only bootstrap; `≤25%` CPBC rule)
   - Lead Magnet Opt-In Page + **VAR Lead Magnet** spec (Valuable $100 test, Actionable in 24h, Readable 1 idea + 1 image)
   - Welcome Flow (`0m / 1h / 2h / 3h` burst + FAQ drip)
   - Mobile-First Sales Page Above the Fold (7-block stack; fits one mobile screen without scrolling) + Rest of Sales Page (passes **No-VSL Test**)
   - VSL outline (`0–5s` proof/mechanism, `5–15s` full offer + 2nd proof, ranked FAQs; length matched to ICP sophistication)
   - Application Form (`4+` DQ + `4+` sales + contact; **explicitly deferred/softened for first 10–20 calls in Initial Funnel**) + DQ Pathway
   - Call Booking Page (`≤72h` rolling window, `≤4h` min notice) + Application Recovery Flow (`<5m` SLA, 7d daily SMS + double-call)
5. **Phase 3 — Shows (`50–70%` B2B target):** Thank You Page (confirmation + prep VSL + SMS-reply & calendar-accept prompts + top FAQ clips), `24h/4h/1h` default reminders, Pre-Call Flow (`4h` cadence up to 18 emails in Scale; `5–8` lean emails in Initial), `≤60s` Closer Selfie Video, `<5m` Closer 3-Option SMS (full-name iOS caller-ID hack) + Double-Call, Single-Screenshot One-Pager + `3–12m` Loom, Retargeting FAQ Videos (organic company-page highlights in Initial → paid retargeting at `100–1,000` tracked bookings), and No-Show Recovery Flow.
6. **Phase 4 — Closes (`15–30%` live close target):** `5–15m` Pre-Call Research Brief template, 5-Step Sales Call Plan (30s intro, 5 self-persuasion Qs, 5–7m demo, `6–12` objections × 3 angles, `3+` closes), **8-Slide Sales Presentation** (`01–08`), 12-Week Human-to-Human Follow-Up Flow, **2-Minute Purchase Package** (Screenshot One-Pager with `24h/48h/7d/90d` milestones + Contract + Stripe Link via Email + SMS), and `90d/180d/365d` Winback Flows (booking-triggered with buyer/active exclusions).
7. **Phase 5 — Conversions ("Unsticking" Assets) & Pre-Traffic 4-Path QA:** Prioritized build roadmap for the 7 sales assets (start with 1 VAR Lead Magnet + 1 Audit Loom in Initial; expand at scale) + full end-to-end self-test checklist across `no-book`, `no-show`, `rebook`, and `buy`.

**Completion criterion:** Every phase has concrete, ICP-specific copy/asset specs, zero fabricated proof in zero-proof mode, and itemized Initial Funnel costs inside budget.

### Step 4 — Deterministic Funnel QA & Budget Validation
Write a structured QA manifest `.direction/funnel-qa.json` and run:

```bash
python3 scripts/check_funnel_qa.py \
  --handoff <target-repo>/.direction/handoff.json \
  --funnel-qa <target-repo>/.direction/funnel-qa.json
```

Fix every reported failure (budget overflow, missing Initial vs. Target staging, missing graduation triggers, fabricated proof in `zero_proof` mode, broken Congruency Trifecta, or missing 4-path QA) and re-run until exit code `0`.

### Step 5 — Publish to Canonical Business Repo & Macro via `business-repo-sync`
Invoke `business-repo-sync` to write `FUNNEL.md` (and optional split docs `FUNNEL_ASSETS.md`, `SALES_SCRIPT.md`, `SALES_SCRIPT_MEMORIZATION.md` for readability), append funnel KPI/graduation rules to `RULES.md` (preserving existing rules and `AGENTS.md` invariants, keeping funnel/script docs **on-demand** in `AGENTS.md` rather than preloaded), and mirror the updated canonical docs into Macro via **Macro MCP** (placing sprint tasks in a real Macro Tasks Project / `macro.initiatives`, not a Drive folder).

**Completion criterion:** `scripts/check_funnel_qa.py` exited `0`, `FUNNEL.md` and `RULES.md` are synced cleanly to the business repo, and Macro MCP sync completed (or emitted an explicit offline-MCP sync list).
