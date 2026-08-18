# skills

Agent Skills I use and maintain. Portable [Agent Skills](https://agentskills.io) format, so they work in Claude Code, Codex, Cursor, and anything else that reads `SKILL.md`.

MIT licensed. Take what is useful.

## Skills

| Skill | What it does |
|---|---|
| [`card`](skills/card) | Pulls a Linear issue into your session as a brief on disk, with comments and attachments, then hands off to whichever skill the card names. Moves the card and comments back when the work is done. |

## Install

Clone anywhere, then symlink the skills you want.

```bash
git clone https://github.com/jtksystems/skills.git ~/skills
~/skills/install.sh card
```

`install.sh` with no arguments lists what is available. It symlinks rather than copies, so `git pull` updates every installed skill and nothing drifts.

To install by hand:

```bash
ln -s ~/skills/skills/card ~/.claude/skills/card
```

Restart your agent afterwards. Skills are read once at session start.

## Requirements

Per-skill requirements are documented in each `SKILL.md`. `card` needs Node 18 or newer and a Linear API key.

## Layout

```
skills/
└── <skill-name>/
    ├── SKILL.md      # frontmatter + instructions, the only required file
    └── scripts/      # deterministic work lives here, not in prose
```

Design notes, if you are writing your own: push anything deterministic into a script and keep `SKILL.md` for the judgment. The description is a routing contract, so it says what the skill does and when to reach for it, never how it works.
