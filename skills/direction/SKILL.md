---
name: direction
description: 'Ideate, research, verify, score, and upgrade a business direction across the Core Seven before building a funnel. Use when evaluating a current business, exploring multiple business models, solving a zero-proof cold start within budget, or running /direction (supports teach mode).'
---

# Direction — Core Seven Business Verification & Proof Engine

Transform founder constraints or an existing business into a deeply researched, adversarially verified, rubric-scored business direction (everything minus the funnel), published to a standardized business repository, ending in a deterministic handoff gate for `/funnel`.

**Canonical Rule — Work With What You've Got:** Query for and enforce the user's real cash budget (upfront capital + monthly spend cap), weekly time, and proof state from Step 1. Every recommendation, acquisition hypothesis, and proof sprint must fit inside those real constraints.

## Mode & Sub-Skill Routing

1. **`teach` mode (optional):** If the user asks for `teach` mode (or `/direction teach`), invoke the `ste100-teach` skill immediately. Keep every stage, research check, script, and gate identical; explain Purpose, Concept, and Action in strict **ASD-STE100 Simplified Technical English** throughout.
2. **Entry Starting Point (ask or infer in Step 1):**
   - **Mode A — Evaluate Current Business:** Intake the current business as-is → research & red-team → score → offer an **optional interactive upgrade loop** if below threshold → emit an explicit **GO / IMPROVE / PIVOT / KILL** verdict (pivoting cleanly into Mode B if scrapped).
   - **Mode B — Deep Exploratory Multi-Business Research:** Intake founder constraints → research **many candidate businesses** deeply in breadth → score **every candidate** with the exact same rubric → rank side-by-side so the user can commit for **many years without second-guessing** (optimizing simultaneously for massive long-term ceiling *and* starting-point accessibility within budget and proof level).

## Workflow

### Step 1 — State-Check & Structured Intake Interview
Check whether the target repository already holds `BUSINESS.md`, `STRATEGY.md`, `ICP.md`, or `.direction/handoff.json`.

Conduct a tight intake interview covering:
1. **Starting Point:** Evaluating an existing business (Mode A) or exploring multiple candidates (Mode B)? Existing repo to update or fresh repo to create?
2. **Work With What You've Got (Mandatory):** Upfront cash budget, monthly operating/ad/tool spend cap, weekly hours available, runway, and team mode (`solo_founder` vs. `closer_team`).
3. **Proof State (Mandatory):** Current verifiable proof (`verified` with exact case studies/metrics/logos/years operating, OR `zero_proof` with zero/insufficient niche case studies).
4. **Founder Profile:** Core skills, unfair advantages, delivery preferences, multi-year ambition (`$1M`, `$10M`, `$50M+`), and risk tolerance.
5. **Mode A only:** Current industry, exact ICP, front-end cold-traffic offer, price, Day-1 cash collected, estimated CAC + fulfillment cost, and current pain/bottleneck.

**Completion criterion:** All 5 intake groups recorded with explicit numbers for cash budget, monthly cap, weekly hours, and proof state.

### Step 2 — Deep Research & Adversarial Verification
Read [references/research-and-redteam.md](references/research-and-redteam.md). Never score from guesses or marketer assumptions.

1. **In Mode B (Exploratory):** Generate 6–12 distinct candidate businesses in **real industries** (rejecting Non-Industries: generic Ecommerce, SaaS, Agencies, Coaches, Consultants, Local/Small Businesses). Research each candidate's average qualified customer LTV, TAM (`~10,000` ICP heuristic), 3-year growth trend, reachability across channels, pain urgency, spending power, copy-paste fulfillment repeatability, and beginner/budget accessibility.
2. **In Mode A (Current Business) & Mode B Finalists:** Run live market research and red-teaming:
   - Verify **Copy-Paste Fulfillment** across Research, Advertising, Funnel, Sales Support, and Measurement.
   - Verify **ICP Channel Experience** (`No DFY for channel-beginners`).
   - Mine **verbatim ICP language** from sales calls (if `≥100` exist) or public Trustpilot/Reddit/G2/Capterra/forum reviews to build the Tier-Locked PCO Matrix and 30-Problem Frequency Table (`x/10`).
   - Validate real vertical CPL/CAC, fulfillment labor cost, and 5-year durability (flag fleeting trends).
   - Audit the **5 Deadliest Pre-Call Objections** (*too expensive, won't work for me, too much work, takes forever, don't trust it*) and check guarantee hygiene (no wide ranges, no uncontrolled outcomes, no "work for free until we do").
3. Log all sources, numbers, and adversarial challenges in `.direction/verification-log.md`.

**Completion criterion:** Every claim behind Industry, ICP, Offer ROI, Unit Economics, and Language is backed by cited research or explicitly marked as an assumption to test.

### Step 3 — Deterministic Core Seven Rubric Scoring
Read [references/core-seven-rubrics.md](references/core-seven-rubrics.md) to assign exact 1–5★ scores (remember: `5★` scores are rare; score the **average qualified customer**, never outliers).

Run the deterministic scorer (for one business or an array of Mode B candidates):

```bash
python3 scripts/score_direction.py --input .direction/score-input.json --markdown-out .direction/scorecard.md
```

Review the computed totals and automatic flags:
- **Industry (`/30`):** `<20` = Poor/Bad exit signal; `≤2` on `LTV`, `Reach`, `Pain`, or `Spending Power` = **Hard Veto**.
- **Offer Part A (`/40`):** Target `≥32/40` (`≥28/40` allowed in `zero_proof` mode only when `perceived_likelihood` is the sole `<4★` item). Iterate every `<4★` category.
- **Offer Part B (`/20`):** `Standardized ≥ 4★` and `Relevant in 5 Years ≥ 4★` required.
- **Unit Economics (`___X`):** `Day-1 Cash Collected ÷ (CAC + Full Fulfillment Cost)` — Tier 1 (`<1.0x`) blocks scaling; Tier 2 (`1.0x–<2.0x`) passes initial phase with path to `2x+`; Tier 3 (`≥2.0x`) is target.
- **Big Idea (`/50`):** Target `≥40/50` (`≥38/50` in `zero_proof` mode); `≤2` on `#1 Simple`, `#2 ICP-Relevant`, `#5 Credible`, or `#8 Offer Logical` = **Fatal Flaw Veto**.
- **Messaging Angles (`/25` each):** Reject any angle with `ICP Match ≤ 2`.
- **Proof (`/20`):** 4 tiers (`Language`, `Content`, `Evidence`, `Time In Business`).

**Completion criterion:** `scripts/score_direction.py` has run cleanly and produced the complete scorecard (plus comparative ranking matrix in Mode B).

### Step 4 — Verdict & Optional Interactive Upgrade Loop
Present the verified scorecard and explicit verdict: **`GO`**, **`IMPROVE`**, **`PIVOT`**, or **`KILL`**.

- If Mode B: Walk the user through the ranked multi-business comparison (highlighting both long-term ceiling and starting-point accessibility) and let the user select the winning candidate.
- If Mode A scores below threshold:
  - Present the exact weakest Core Seven links (Theory of Constraints) and ask whether the user wants to run the **optional interactive upgrade loop** (propose structural fixes to ICP tier, Must-Buy angle, Pure Dollar ROI math, 24h quick wins, DFY effort removal, upfront cash terms, or Big Idea → re-verify → re-run `score_direction.py`).
  - If the underlying Industry fails `<20/30`, hits a single-criterion veto, or is an unfixable Non-Industry, issue an explicit **KILL / PIVOT** verdict and offer to transition immediately into Mode B.

**Completion criterion:** User confirms the chosen business direction (or accepts a KILL/PIVOT transition).

### Step 5 — Conditional Zero-Proof Pre-Strategy & Sprint Plan
Check the founder's `proof_state`:
- **`verified` (existing vertical case studies, `evidence >= 3`):** Record verified proof assets mapped by objection, confirm zero-proof sprint is not required, and proceed to Step 6.
- **`zero_proof` (no or insufficient vertical proof):** Read [references/zero-proof-playbook.md](references/zero-proof-playbook.md) and build an executable, budget-capped **Zero-Proof Sprint Plan** that explicitly addresses where Matt's framework assumes existing proof:
  1. Push **Tier 1 Proof (`Language`)** to `≥4/5` using verbatim ICP language mining.
  2. Scope **1–3 Tier 2 Monster Content Assets** (deep audit/teardown, unedited build walkthrough, or course) so prospects get personal proof before paying.
  3. Calibrate ICP buyer type (founder-led vs. risk-averse corporate employees) and select the fastest budget-valid **Tier 3 Evidence Acquisition Mechanism** (strictly scoped free/discounted pilot, audit-first wedge, or risk-reversed founding cohort) with exact timeline, deliverables, and `total_cost <= cash_budget_upfront`.

**Completion criterion:** Either verified proof assets are cataloged OR a concrete, budget-valid Zero-Proof Sprint Plan is locked in.

### Step 6 — Hard Handoff Gate (Deterministic)
Run the hard gate script before emitting the handoff to `/funnel`:

```bash
python3 scripts/check_handoff_gate.py \
  --input .direction/score-input.json \
  --out .direction/handoff.json
```

- **Exit `0` (`UNLOCKED`):** Handoff artifact `.direction/handoff.json` is valid and ready for `/funnel`.
- **Exit `1` (`BLOCKED`):** **Refuse handoff to `/funnel`.** Present every failing check and remediation lever from the script output; return to Step 4 or Step 5 (or issue KILL/PIVOT).

### Step 7 — Publish to Canonical Business Repo via `business-repo-sync`
Invoke the `business-repo-sync` skill to write `BUSINESS.md`, `ICP.md`, `STRATEGY.md`, and `RULES.md` into the target business repository (creating fresh with two-tier `AGENTS.md` context loading and `CLAUDE.md` pointing to `@AGENTS.md`, or merging non-destructively while checking `AGENTS.md` for contradictions). Mirror to an external workspace only if the user explicitly requests one.

**Completion criterion:** `.direction/handoff.json` exists with verified gate status, canonical business repo files are written without overwriting user `AGENTS.md` rules, and `CLAUDE.md` points to `@AGENTS.md` on fresh repos.
