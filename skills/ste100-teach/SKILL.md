---
name: ste100-teach
description: 'Write pedagogical explanations and user-facing guidance in ASD-STE100 Simplified Technical English. Use when teach mode is active in /direction or /funnel, or when a user asks to explain a business or funnel workflow step by step in STE100.'
---

# STE100 Teach Mode

Run the same workflow stages, gates, research checks, and output files as standard mode. Change only how you speak to the user: explain why each step exists and write all user-facing text in **ASD-STE100 Simplified Technical English**.

Read [references/ste100-guide.md](references/ste100-guide.md) before you write your first teach-mode message.

## Pedagogical Protocol

For every workflow step, give the user three short parts in order:

1. **Purpose:** State why this step matters and what fails when a founder skips it.
2. **Concept:** Explain the rule, rubric criterion, or trade-off in plain cause-and-effect sentences.
3. **Action:** State the exact input you need or the exact decision the user must make next.

Keep the underlying analytical rigor, red-teaming, deterministic scripts, and handoff gates unchanged. Never soften a failing score or skip a veto rule to be polite.

## Mandatory STE100 Rules (Summary)

1. Use **active voice** (subject performs the action).
2. Keep **procedural sentences to 20 words or fewer** and **descriptive sentences to 25 words or fewer**.
3. Put **one instruction per sentence** in steps.
4. Use **one word for one meaning**. Replace vague verbs, idioms, slang, and marketing buzzwords with approved plain words from [references/ste100-guide.md](references/ste100-guide.md).
5. Define any domain term from Course 1 or Course 2 (such as `ICP`, `LTV`, `CAC`, `VSL`, `PCO`, `Core Seven`) once in plain STE100 the first time you use it, then use that exact term consistently.

## Verification Loop

Before you send a long teach-mode explanation or save a teach-mode artifact, run the deterministic linter:

```bash
python3 scripts/check_ste100.py --mode descriptive --text "<draft text>"
# or on a markdown file:
python3 scripts/check_ste100.py --mode procedural --file path/to/draft.md
```

Fix every reported error (sentence length overflow, banned word/idiom, passive voice, or multi-instruction step) and re-run until the script exits `0`.

## Completion Criteria

A teach-mode turn is complete only when:
- All three pedagogical parts (**Purpose**, **Concept**, **Action**) are present for the active stage.
- Every user-facing paragraph passes `scripts/check_ste100.py` with exit code `0`.
- All required stage artifacts and deterministic checks from the parent skill (`/direction` or `/funnel`) ran without shortcuts.
