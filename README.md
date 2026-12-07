# skills

Agent Skills I use and maintain. Portable [Agent Skills](https://agentskills.io) format, so they work in Claude Code, Codex, Cursor, and anything else that reads `SKILL.md`.

MIT licensed. Take what is useful.

## Skills

| Skill | What it does |
|---|---|
| [`direction`](skills/direction) | Ideate, research, verify, score, and upgrade a business direction across the Core Seven (`Industry`, `ICP`, `Offer`, `Unit Economics`, `Big Idea`, `Messaging`, `Proof`), solve zero-proof cold starts within budget, and gate handoff to `/funnel`. |
| [`funnel`](skills/funnel) | Design a budget-aware two-stage 5-phase funnel (**Initial Bootstrap Funnel** + **Target Scale Funnel** + graduation triggers) chained strictly onto `/direction`'s verified handoff. |
| [`ste100-teach`](skills/ste100-teach) | Composable sub-skill enforcing pedagogical `teach` mode in ASD-STE100 Simplified Technical English with a deterministic style linter. |
| [`business-repo-sync`](skills/business-repo-sync) | Composable sub-skill scaffolding or non-destructively updating canonical business repos (`BUSINESS.md`, `ICP.md`, `STRATEGY.md`, `FUNNEL.md`, `RULES.md`, `AGENTS.md`) and mirroring them to Macro via Macro MCP. |
| [`card`](skills/card) | Retired. It worked on Linear cards; it now exits with a pointer to its replacement. |

## Install

Clone anywhere, then symlink the skills you want.

```bash
git clone https://github.com/jtksystems/skills.git ~/skills
~/skills/install.sh direction funnel ste100-teach business-repo-sync
```

`install.sh` with no arguments lists what is available. It symlinks rather than copies, so `git pull` updates every installed skill and nothing drifts.

To install into a specific project's `.claude/skills` directory:

```bash
SKILLS_DIR=/path/to/repo/.claude/skills ~/skills/install.sh direction funnel ste100-teach business-repo-sync
```

Restart your agent afterwards. Skills are read once at session start.

## Requirements

Per-skill requirements are documented in each `SKILL.md`. All bundled deterministic scripts use Python 3 standard library only (no external packages required).

## Layout

```
skills/
└── <skill-name>/
    ├── SKILL.md      # frontmatter + instructions, the only required file
    ├── references/   # distilled domain frameworks loaded on demand
    └── scripts/      # deterministic work lives here, not in prose
```

Design notes, if you are writing your own: push anything deterministic into a script and keep `SKILL.md` for the judgment. The description is a routing contract, so it says what the skill does and when to reach for it, never how it works.
