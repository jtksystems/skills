#!/usr/bin/env python3
"""
Deterministic canonical business repository inspector, scaffolder, and non-destructive merger.

Actions:
  inspect  - Audit repo state (fresh vs existing), existing frontmatter, and AGENTS.md
             heuristics/navigation/communication rules & potential contradictions.
  apply    - Write/merge canonical business files while preserving YAML frontmatter,
             archiving superseded direction on pivot, and integrating AGENTS.md safely.

Exit codes:
  0 = success
  1 = error (invalid args / missing payload)
  2 = blocked by unresolved AGENTS.md contradictions (surface to user first)
"""
import argparse
import datetime
import json
import os
import re
import shutil
import sys

CANON_FILES = [
    "BUSINESS.md",
    "ICP.md",
    "STRATEGY.md",
    "FUNNEL.md",
    "FUNNEL_ASSETS.md",
    "SALES_SCRIPT.md",
    "SALES_SCRIPT_MEMORIZATION.md",
    "RULES.md",
]
FENCE_START = "<!-- business-canon:start -->"
FENCE_END = "<!-- business-canon:end -->"

DEFAULT_AGENTS_POINTER = """## Context Loading Policy

### Always Read First
Read these core files at the start of every session to stay anchored on offer, ICP, and guardrails:
- [BUSINESS.md](BUSINESS.md) — Executive business overview, Core Seven summary, budget, and proof stage.
- [ICP.md](ICP.md) — Tier-locked buyer profile, disqualifiers, PCO matrix, and verbatim language bank.
- [STRATEGY.md](STRATEGY.md) — Cold-traffic offer, Dollar ROI math, scorecards, unit economics, Big Idea, messaging, and proof plan.
- [RULES.md](RULES.md) — Non-negotiable operating guardrails, budget caps, guarantee hygiene, and kill/pivot rules.

### Load On-Demand Only (Do Not Preload)
Read these only when your task directly touches that area (keeps context windows lean):

| When your task touches… | Read |
|---|---|
| Funnel stages, stack budget, or Graduation Triggers | [FUNNEL.md](FUNNEL.md) |
| Sales page copy, VSL, email/SMS drips, visual frames, or 4-path QA | [FUNNEL_ASSETS.md](FUNNEL_ASSETS.md) |
| Sales call structure, discovery questions, or objection matrix | [SALES_SCRIPT.md](SALES_SCRIPT.md) |
| Spoken-word memorization script edits | [SALES_SCRIPT_MEMORIZATION.md](SALES_SCRIPT_MEMORIZATION.md) |
| Individual Macro doc, canvas, spreadsheet, or sprint task IDs | [.direction/macro-sync.json](.direction/macro-sync.json) |
| Auditing `/direction` -> `/funnel` handoff only (skip in normal work) | [.direction/handoff.json](.direction/handoff.json) |"""

DEFAULT_FRESH_AGENTS = f"""# Business Repository Agent Guide

{FENCE_START}
{DEFAULT_AGENTS_POINTER}
{FENCE_END}
"""


def split_frontmatter(text: str):
    """Return (frontmatter_block_or_none, body)."""
    m = re.match(r"^(---\r?\n[\s\S]*?\r?\n---\r?\n?)", text)
    if not m:
        return None, text
    return m.group(1), text[m.end():]


def update_frontmatter_date(fm: str, date_str: str) -> str:
    if re.search(r"^last_updated:", fm, re.MULTILINE):
        return re.sub(r"^last_updated:.*$", f"last_updated: {date_str}", fm, flags=re.MULTILINE)
    return fm.rstrip("\n")[:-3] + f"last_updated: {date_str}\n---\n"


def inspect_agents_md(path: str) -> dict:
    if not os.path.exists(path):
        return {
            "exists": False,
            "has_canon_fence": False,
            "preserved_sections": [],
            "potential_contradictions": [],
        }

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    headings = re.findall(r"^#{1,3}\s+(.+)$", text, re.MULTILINE)
    has_fence = FENCE_START in text and FENCE_END in text
    contradictions = []

    # Check scope-neutrality / parent traversal rules
    if re.search(r"scope-neutral|parent traversal|never assume which organisation|do not name", text, re.IGNORECASE):
        contradictions.append({
            "type": "scope_neutrality",
            "reason": "Existing AGENTS.md declares scope-neutrality or parent traversal across nested repos. Avoid naming the specific business inside root AGENTS.md unless the user approves.",
        })

    # Check embedded strategy / ICP / offer claims that may drift or conflict with new canon
    if re.search(r"\b(strategy|icp|offer|price|guarantee|clinic|msp|agency)\b", text, re.IGNORECASE):
        lines = [
            f"L{idx}: {line.strip()}"
            for idx, line in enumerate(text.splitlines(), 1)
            if re.search(r"\b(strategy|icp|offer|price|guarantee)\b", line, re.IGNORECASE)
        ][:8]
        contradictions.append({
            "type": "embedded_strategy_references",
            "reason": "Existing AGENTS.md contains strategy, ICP, offer, pricing, or guarantee statements that may conflict with the updated business canon. Review with the user before updating.",
            "matching_lines": lines,
        })

    # Check communication / formatting / approval rules
    if re.search(r"ask .* before|never write|communication|tone|voice|design system", text, re.IGNORECASE):
        contradictions.append({
            "type": "existing_agent_rules",
            "reason": "Existing AGENTS.md contains agent communication, approval, or design-system rules. Confirm no new business rule overrides these without explicit user approval.",
        })

    return {
        "exists": True,
        "has_canon_fence": has_fence,
        "preserved_sections": headings,
        "potential_contradictions": contradictions,
    }


def inspect_repo(repo_path: str) -> dict:
    exists = os.path.isdir(repo_path)
    existing_canon = {}
    if exists:
        for fname in CANON_FILES:
            fpath = os.path.join(repo_path, fname)
            if os.path.exists(fpath):
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read()
                fm, _ = split_frontmatter(content)
                existing_canon[fname] = {
                    "exists": True,
                    "has_frontmatter": fm is not None,
                    "bytes": len(content.encode("utf-8")),
                }
            else:
                existing_canon[fname] = {"exists": False}

    agents_info = inspect_agents_md(os.path.join(repo_path, "AGENTS.md")) if exists else {
        "exists": False,
        "has_canon_fence": False,
        "preserved_sections": [],
        "potential_contradictions": [],
    }
    any_existing = agents_info["exists"] or any(v["exists"] for v in existing_canon.values())
    return {
        "repo_path": os.path.abspath(repo_path),
        "repo_exists": exists,
        "repo_mode": "existing" if any_existing else "fresh",
        "agents_md": agents_info,
        "existing_canon": existing_canon,
        "handoff_exists": os.path.exists(os.path.join(repo_path, ".direction", "handoff.json")),
    }


def apply_sync(
    repo_path: str,
    payload_path: str,
    agents_resolution: str,
    archive_pivot: bool,
    confirm_contradictions_resolved: bool,
) -> int:
    with open(payload_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    os.makedirs(repo_path, exist_ok=True)
    audit = inspect_repo(repo_path)
    date_str = payload.get("date") or datetime.date.today().isoformat()
    files_map = payload.get("files", {})
    pointer_block = payload.get("agents_pointer_block") or DEFAULT_AGENTS_POINTER

    agents_path = os.path.join(repo_path, "AGENTS.md")
    agents_audit = audit["agents_md"]

    # Hard guard: never touch existing AGENTS.md if unresolved contradictions exist
    if (
        agents_audit["exists"]
        and agents_resolution != "skip-scope-neutral"
        and agents_audit["potential_contradictions"]
        and not confirm_contradictions_resolved
    ):
        print(json.dumps({
            "status": "BLOCKED_CONTRADICTIONS",
            "message": "Existing AGENTS.md has potential contradictions or user rules. Present them to the user and re-run with --confirm-contradictions-resolved or --agents-resolution skip-scope-neutral.",
            "contradictions": agents_audit["potential_contradictions"],
        }, indent=2))
        return 2

    archived = []
    if archive_pivot:
        archive_dir = os.path.join(repo_path, "archives", f"{date_str}-superseded-direction")
        for fname in ("BUSINESS.md", "STRATEGY.md", "ICP.md", "FUNNEL.md"):
            src = os.path.join(repo_path, fname)
            if os.path.exists(src) and fname in files_map:
                os.makedirs(archive_dir, exist_ok=True)
                dst = os.path.join(archive_dir, fname)
                shutil.copy2(src, dst)
                archived.append(dst)

    written = []
    for fname, new_content in files_map.items():
        if fname not in CANON_FILES:
            print(f"Error: unsupported canonical filename '{fname}'", file=sys.stderr)
            return 1
        fpath = os.path.join(repo_path, fname)
        final_content = new_content
        if os.path.exists(fpath):
            with open(fpath, "r", encoding="utf-8") as f:
                old_text = f.read()
            old_fm, _ = split_frontmatter(old_text)
            new_fm, new_body = split_frontmatter(new_content)
            if old_fm and not new_fm:
                # Preserve existing repo frontmatter (e.g. search-index metadata)
                preserved_fm = update_frontmatter_date(old_fm, date_str)
                final_content = preserved_fm + "\n" + new_body.lstrip("\n")
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(final_content.rstrip() + "\n")
        written.append(fname)

    # Handle AGENTS.md cleanly
    agents_action = "unchanged"
    if agents_resolution == "create":
        if agents_audit["exists"]:
            print("Error: AGENTS.md already exists; use integrate-block or skip-scope-neutral.", file=sys.stderr)
            return 1
        with open(agents_path, "w", encoding="utf-8") as f:
            f.write(f"# Business Repository Agent Guide\n\n{FENCE_START}\n{pointer_block.strip()}\n{FENCE_END}\n")
        agents_action = "created"
    elif agents_resolution == "integrate-block":
        fenced = f"{FENCE_START}\n{pointer_block.strip()}\n{FENCE_END}"
        if not agents_audit["exists"]:
            with open(agents_path, "w", encoding="utf-8") as f:
                f.write(f"# Business Repository Agent Guide\n\n{fenced}\n")
            agents_action = "created"
        else:
            with open(agents_path, "r", encoding="utf-8") as f:
                old_agents = f.read()
            if FENCE_START in old_agents and FENCE_END in old_agents:
                updated = re.sub(
                    re.escape(FENCE_START) + r"[\s\S]*?" + re.escape(FENCE_END),
                    fenced,
                    old_agents,
                    count=1,
                )
                agents_action = "updated_fenced_block"
            else:
                updated = old_agents.rstrip() + "\n\n" + fenced + "\n"
                agents_action = "appended_fenced_block"
            with open(agents_path, "w", encoding="utf-8") as f:
                f.write(updated)
    elif agents_resolution == "skip-scope-neutral":
        agents_action = "preserved_unchanged"

    # Ensure CLAUDE.md points cleanly to AGENTS.md on fresh repos without overwriting existing CLAUDE.md
    claude_path = os.path.join(repo_path, "CLAUDE.md")
    claude_action = "preserved_existing" if os.path.exists(claude_path) else "unchanged"
    if agents_resolution != "skip-scope-neutral" and os.path.exists(agents_path) and not os.path.exists(claude_path):
        with open(claude_path, "w", encoding="utf-8") as f:
            f.write("@AGENTS.md\n")
        claude_action = "created_pointer"

    print(json.dumps({
        "status": "OK",
        "repo_path": os.path.abspath(repo_path),
        "written_files": written,
        "archived_files": archived,
        "agents_md_action": agents_action,
        "claude_md_action": claude_action,
    }, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Inspect or non-destructively sync canonical business repo files."
    )
    sub = parser.add_subparsers(dest="action", required=True)

    p_ins = sub.add_parser("inspect", help="Audit repo state and AGENTS.md contradictions.")
    p_ins.add_argument("--repo", required=True, help="Path to target business repository.")

    p_app = sub.add_parser("apply", help="Write/merge canonical business files.")
    p_app.add_argument("--repo", required=True, help="Path to target business repository.")
    p_app.add_argument("--payload", required=True, help="Path to sync payload JSON file.")
    p_app.add_argument(
        "--agents-resolution",
        choices=["create", "integrate-block", "skip-scope-neutral"],
        required=True,
        help="How to handle AGENTS.md.",
    )
    p_app.add_argument(
        "--archive-pivot",
        action="store_true",
        help="Archive superseded BUSINESS/STRATEGY/ICP/FUNNEL files before overwriting.",
    )
    p_app.add_argument(
        "--confirm-contradictions-resolved",
        action="store_true",
        help="Set only after presenting AGENTS.md contradictions to the user and getting resolution.",
    )

    args = parser.parse_args()
    if args.action == "inspect":
        print(json.dumps(inspect_repo(args.repo), indent=2))
        sys.exit(0)
    else:
        rc = apply_sync(
            args.repo,
            args.payload,
            args.agents_resolution,
            args.archive_pivot,
            args.confirm_contradictions_resolved,
        )
        sys.exit(rc)


if __name__ == "__main__":
    main()
