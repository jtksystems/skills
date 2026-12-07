# Deep Research, Verbatim Language Mining & Adversarial Red-Teaming

## Table of Contents
1. [Multi-Business Exploratory Research Protocol (Mode B)](#1-multi-business-exploratory-research-protocol-mode-b)
2. [Non-Industry & Copy-Paste Fulfillment Audit](#2-non-industry--copy-paste-fulfillment-audit)
3. [TAM, Growth & Reachability Verification](#3-tam-growth--reachability-verification)
4. [Verbatim Language Mining (No-Call-Recording Protocol)](#4-verbatim-language-mining-no-call-recording-protocol)
5. [Adversarial Red-Team Checklist](#5-adversarial-red-team-checklist)

---

## 1. Multi-Business Exploratory Research Protocol (Mode B)

The goal of Mode B is a **multi-year conviction decision** — a business with massive room to grow *and* realistic accessibility from the founder's actual starting point (including zero proof and constrained budget).

1. **Filter out Non-Industries immediately** before spending research depth: reject generic Ecommerce, generic SaaS, generic Agencies, Coaches, Consultants, Local Businesses, and Small Businesses in general.
2. **Generate 6–12 concrete Real-Industry candidates** anchored to the founder's skills, delivery mode, and budget (e.g., Managed IT/MSPs, Residential HVAC 3+ crews, Commercial Roofing, Dental Implant Clinics, MedSpas, Wealth Management, Personal Injury / Family Law, Insurance sub-verticals, Industrial B2B compliance).
3. **Run parallel deep research across every candidate** collecting cited facts for all 6 Industry criteria:
   - Average qualified client's **customer gross-profit LTV** (not outlier enterprise deals)
   - Reachable ICP count (**`~10,000` qualified businesses heuristic**, unless ultra-high LTV justifies fewer)
   - **3-year market trajectory** (growing, stable, or shrinking demand/spending/buyer count)
   - Direct listability & gatekeeper density across **Paid Ads, Content, Outreach, Partnerships**
   - Pain severity (**Legal > Functional > Competitive > Nice-to-Have**)
   - **Spending power** relative to target upfront price
   - **Starting-point accessibility** (can a zero-proof / constrained-budget founder enter via founder-led buyers and non-paid outreach/partnerships without needing `$20k+` ad float or Fortune 500 procurement?)
4. **Score every candidate deterministically** using `scripts/score_direction.py` and present a side-by-side ranked comparison matrix showing: Industry `/30`, Vetoes, Copy-Paste score, Long-Term Ceiling, Starting-Point Accessibility, and Recommended Action.
5. **Deep-dive the top 1–2 finalists** through full ICP, Offer, Unit Economics, Big Idea, Messaging, and Proof scoring before final lock-in.

---

## 2. Non-Industry & Copy-Paste Fulfillment Audit

An industry is chosen primarily for **fulfillment scalability**, not marketing ease. Test whether Client A's winning system clones to Client B (swapping only name, logo, and territory) across all 5 workstreams:

| Workstream | Copy-Paste Pass Criterion | Failure Signal (Non-Industry) |
|---|---|---|
| **Research** | Same buyer problems, questions, and objections repeat across clients. | Every new client requires fresh audience research. |
| **Advertising / Outreach** | Winning hooks, angles, and formats port cleanly across geographies. | Winning creative for Client A fails on Client B. |
| **Funnel** | Same landing page structure, qualification questions, and follow-up sequence. | Every client needs a custom funnel architecture. |
| **Sales Support** | Same call script, pre-call brief, and objection responses work across clients. | Each client sells a totally different product/motion. |
| **Measurement** | Identical KPIs, tracking, and reporting template. | Bespoke dashboards and metrics per client. |

If `< 4 of 5` workstreams clone cleanly, mark `is_real_industry: false` or narrow the vertical until fulfillment is copy-pasteable.

---

## 3. TAM, Growth & Reachability Verification

Verify each claim with external evidence rather than intuition:
- **TAM (`Large Market`):** Query industry association reports, census/NAICS counts, Apollo/Clay/Google Maps estimates, or directory counts filtered by the **exact ICP tier** (e.g., US/UK MSPs with 5–50 staff, not "all IT companies"). Flag markets `< 10,000` reachable ICPs unless average contract value exceeds `$50k+/yr`.
- **3-Year Trend (`Growing Market`):** Check 3-year revenue growth, firm count, regulatory tailwinds, and spending shifts. Distinguish true market growth from relabeling.
- **Buyer Channel Experience (`No DFY for Channel-Beginners`):** Verify whether the target ICP *already buys* this category (e.g., already buys leads, runs ads, pays for compliance, hires agencies). Selling DFY to first-time channel buyers predicts `~5%` reorder/retention.

---

## 4. Verbatim Language Mining (No-Call-Recording Protocol)

Never write copy in marketer jargon. Extract exact phrasing that proves Tier 1 (`Language`) mastery:

1. **If `>= 100` sales call recordings exist:** Transcribe and cluster recurring Problems, Circumstances, Outcomes, and Objections preserving exact buyer words.
2. **If `< 100` calls exist (or zero-proof cold start):** Mine public places where the exact ICP complains and compares vendors:
   - **Review sites:** Trustpilot, G2, Capterra, Clutch, Google Reviews of competitors/incumbents
   - **Communities:** Vertical subreddits, Quora, Facebook/LinkedIn groups, industry forums, podcast interviews
3. **Frequency Scoring (Framework Part A):**
   - Collect **30 distinct problems** in verbatim phrasing (do not collapse 80%-similar angles prematurely; separate Problem vs. Circumstance vs. Outcome).
   - Estimate/count frequency across a **10-prospect sample** (`x/10`), rank highest to lowest, and mark `YES/NO` for Big Idea tie-back.
4. **Sophistication Lingo Check:** Identify `3–5` exact insider terms this ICP tier uses (and beginner terms to ban — e.g., `contribution margin / incrementality / payback period` instead of `ROAS`; `quarterly targets / sales team calendar` instead of `make the phone ring`).

---

## 5. Adversarial Red-Team Checklist

Before finalizing scores, attack the business direction across 7 failure modes and log every finding in `.direction/verification-log.md`:

1. **Outlier Bias Check:** Are LTV, pricing, or market numbers anchored on the top 5% of clients instead of the *average qualified customer*?
2. **Cash-Flow Trough Check:** Does `Day-1 Cash Collected` actually cover `CAC + Full Fulfillment Cost`, or is it hiding behind a 12-month payment plan (`Tier 1 <1x`) or a 30–90 day sales-cycle float that exceeds the founder's cash budget?
3. **5 Deadliest Pre-Call Objections Check:** Would a cold prospect silently bounce on *"Too expensive"*, *"Probably won't work for me"*, *"Sounds like too much work"*, *"This will probably take forever"*, or *"I don't trust this"*?
4. **Guarantee & Control Boundary Check:** Does the offer guarantee an outcome the provider cannot control (like closed deals instead of leads/calls), use a wide range (`5–50`), or promise *"work for free until we do"*?
5. **ICP Tier Leak Check:** Does any headline, angle, or promise accidentally speak to a lower/beginner tier (which poisons ad pixels and attracts unqualified leads)?
6. **Trend Half-Life Check:** Would a single platform policy change or 6-month AI hype shift kill this offer (`Relevant in 5 Years < 4★`)?
7. **Employee vs. Founder Risk-Aversion Check:** If pitching corporate employees/VPs without Tier 3/4 proof, why wouldn't they pick a safer incumbent to protect their job? (If unanswered, step down to founder-led buyers or insert a low-friction Zero-Proof Sprint wedge.)
