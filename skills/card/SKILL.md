---
name: card
description: Retired. This copy of the card skill no longer runs. The installed card skill is ~/.claude/skills/card, from the Life repo at infra/claude/skills/card.
---

# card (retired)

This copy is retired. It worked on Linear cards, and cards are now IntelligenOS (IOS) tasks.

The installed card skill is `~/.claude/skills/card`, which links to `infra/claude/skills/card` in
the Life repo. Use that one. Its rule is `CARDS.md` in the fleet repo.

`scripts/card.mjs` and `scripts/card-done.mjs` exit 1 and point there. They make no Linear call.
