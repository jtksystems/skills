# ASD-STE100 Simplified Technical English Guide for Teach Mode

## Table of Contents
1. [Core Writing Rules](#1-core-writing-rules)
2. [Sentence Length and Structure Limits](#2-sentence-length-and-structure-limits)
3. [Approved Domain Technical Names](#3-approved-domain-technical-names)
4. [Unapproved Words and STE100 Replacements](#4-unapproved-words-and-ste100-replacements)
5. [Before and After Examples](#5-before-and-after-examples)

---

## 1. Core Writing Rules

ASD-STE100 (Simplified Technical English) removes ambiguity so a reader understands each rule on the first read.

1. **One word, one meaning.** Use each word only with its approved meaning and part of speech.
2. **Active voice only.** Name the actor before the verb.
   - Correct: `The script checks your score.`
   - Incorrect: `Your score is checked by the script.`
3. **Imperative verbs for instructions.** Start each action step with a clear command verb (`Calculate`, `Compare`, `List`, `Record`, `Remove`, `Verify`).
4. **One instruction per sentence.** Split compound instructions into separate numbered steps or sentences.
5. **Short paragraphs.** Keep each paragraph to 6 sentences or fewer. Use vertical lists when you show 3 or more items.
6. **Avoid noun clusters.** Keep noun phrases to 3 words or fewer (`cold traffic offer`, not `cold paid traffic front-end acquisition offer architecture`).
7. **Avoid idioms, slang, and filler.** Remove conversational fluff, metaphors, and profanity from user-facing explanations.

---

## 2. Sentence Length and Structure Limits

| Text Type | Maximum Words per Sentence | Structure Rule |
|---|---|---|
| **Procedural** (steps, checklists, user actions) | **20 words** | Start with an imperative verb; 1 action per sentence. |
| **Descriptive** (purpose, concept, rubric explanation) | **25 words** | Active voice; clear subject-verb-object order. |

Use `scripts/check_ste100.py --help` to inspect exact linting thresholds and JSON output fields.

---

## 3. Approved Domain Technical Names

Under ASD-STE100, project-specific **Technical Names** are permitted when defined once and used consistently. The approved technical names for `/direction` and `/funnel` are:

- `Core Seven` — The 7 parts of a business (`Industry`, `ICP`, `Offer`, `Unit Economics`, `Big Idea`, `Messaging`, `Proof`).
- `ICP` — Ideal Customer Profile: the exact person or company that buys from you.
- `LTV` — Lifetime Value: total gross profit from one customer over the full relationship.
- `CAC` — Customer Acquisition Cost: total money spent to get one paying customer.
- `PCO` — Problems, Circumstances, and Outcomes of the ICP.
- `Cash Collection Multiple` — Day-1 cash collected divided by `(CAC + Full Fulfillment Cost)`.
- `Big Idea` — The one central belief that makes your offer feel logical.
- `Zero-Proof Sprint` — A short, budget-capped plan to earn real proof before scaling.
- `Congruency Trifecta` — Alignment of the ad, mobile above-the-fold page, and first 15 seconds of the VSL.
- `VSL` — Video Sales Letter: a short sales video on the sales page.
- `DQ` — Disqualification: routing an unqualified applicant away from the sales calendar.
- `VAR` — Valuable, Actionable, Readable standard for a lead magnet.
- `Initial Funnel` — The lean funnel built to fit your current cash budget and proof level.
- `Target Funnel` — The full 5-phase funnel built for scale after graduation triggers pass.

---

## 4. Unapproved Words and STE100 Replacements

Replace these common unapproved words, buzzwords, and multi-meaning terms with their STE100 equivalents:

| Unapproved Word / Phrase | STE100 Replacement |
|---|---|
| `leverage`, `utilize`, `harness` | `use` |
| `implement`, `execute` | `do`, `build`, `run`, `apply` |
| `ensure`, `make sure` | `verify`, `confirm` |
| `prior to` | `before` |
| `subsequent to` | `after` |
| `in order to` | `to` |
| `approximately`, `roughly` | `about` |
| `commence`, `initiate`, `kick off` | `start` |
| `terminate`, `cease` | `stop`, `end` |
| `obtain`, `acquire` (general) | `get` |
| `assist`, `facilitate` | `help` |
| `sufficient`, `adequate` | `enough` |
| `demonstrate`, `showcase` | `show` |
| `eliminate`, `eradicate` | `remove` |
| `optimize` | `improve` |
| `maximize` | `increase` |
| `minimize` | `reduce` |
| `synergy`, `flywheel`, `unlock`, `supercharge` | *(state the literal cause and effect)* |
| `crush it`, `nail it`, `no-brainer`, `move the needle` | *(remove slang; state the measured result)* |
| `due to the fact that` | `because` |
| `in the event that` | `if` |
| `a number of`, `numerous` | `many` (or give the exact count) |
| `modify`, `adjust` | `change` |
| `determine`, `ascertain` | `find`, `calculate`, `decide` |
| `indicate`, `signify` | `show` |
| `currently`, `presently` | `now` |
| `additional`, `further` | `more`, `other` |
| `require` (noun-heavy) | `need` |

---

## 5. Before and After Examples

### Example 1 — Explaining the Industry Veto Rule
- **Non-STE100:** *"Even if your overall industry score looks decent on paper, having a super weak score on LTV or spending power will basically kneecap your ability to scale."*
- **STE100 (Descriptive, ≤25 words/sentence):**
  > **Purpose:** This check stops you from picking a market that cannot pay your price.
  > **Concept:** Four factors can block growth by themselves: `LTV`, `Easy to Reach`, `Significant Pain`, and `Spending Power`. If any of these four scores `1` or `2`, the industry fails even when the total score is `20` or higher.
  > **Action:** Check the four scores in your table now. If any score is `1` or `2`, choose a different industry or target a wealthier `ICP`.

### Example 2 — Explaining Budget-Constrained Funnel Staging
- **Non-STE100:** *"Since you're bootstrapping without case studies, we shouldn't try to utilize a massive paid ad retargeting machine right out of the gate; instead we'll build a lean MVP funnel first."*
- **STE100 (Descriptive, ≤25 words/sentence):**
  > **Purpose:** You must work with the money and proof you have now.
  > **Concept:** Paid retargeting ads need `100` to `1,000` tracked bookings before ad platforms deliver them. Because you do not have that volume yet, we build an `Initial Funnel` first. You upgrade to the `Target Funnel` when you hit clear revenue and proof triggers.
  > **Action:** Tell me your upfront cash budget, your monthly spend cap, and your weekly hours.
