#!/usr/bin/env python3
"""
Deterministic ASD-STE100 Simplified Technical English linter for teach mode.

Checks:
- Sentence word-count limits (<=20 procedural, <=25 descriptive)
- Unapproved / non-STE100 words, buzzwords, idioms, and profanity
- Passive-voice constructions (be-verb + past participle heuristic)
- Compound multi-instruction procedural sentences

Exit codes:
  0 = pass (zero errors)
  1 = violations found
  2 = invalid CLI usage
"""
import argparse
import json
import re
import sys

BANNED_REPLACEMENTS = {
    "leverage": "use",
    "utilize": "use",
    "utilisation": "use",
    "utilization": "use",
    "harness": "use",
    "commence": "start",
    "initiate": "start",
    "kick off": "start",
    "terminate": "stop",
    "cease": "stop",
    "obtain": "get",
    "assist": "help",
    "facilitate": "help",
    "sufficient": "enough",
    "adequate": "enough",
    "demonstrate": "show",
    "showcase": "show",
    "eliminate": "remove",
    "eradicate": "remove",
    "optimize": "improve",
    "maximize": "increase",
    "minimize": "reduce",
    "prior to": "before",
    "subsequent to": "after",
    "in order to": "to",
    "due to the fact that": "because",
    "in the event that": "if",
    "approximately": "about",
    "roughly": "about",
    "numerous": "many",
    "modify": "change",
    "ascertain": "find",
    "indicate": "show",
    "currently": "now",
    "presently": "now",
    "additional": "more",
    "synergy": "(state literal cause and effect)",
    "supercharge": "(state literal improvement)",
    "no-brainer": "(state literal value)",
    "crush it": "(state literal result)",
    "move the needle": "(state literal metric change)",
    "game-changer": "(state literal difference)",
    "fuck": "(remove profanity)",
    "fucking": "(remove profanity)",
    "shit": "(remove profanity)",
    "shitty": "(remove profanity)",
}

PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:not\s+)?(?:always\s+|usually\s+|often\s+)?([a-z]+ed|built|made|done|sent|given|shown|taken|written|found|kept|run|set|put|sold|paid|chosen|drawn|known|seen|told)\b",
    re.IGNORECASE,
)

# Common predicate adjectives that look like past participles
PASSIVE_WHITELIST = {
    "based", "needed", "required", "verified", "approved", "qualified",
    "unqualified", "standardized", "locked", "unlocked", "blocked", "ready",
    "finished", "completed", "fixed", "closed", "open", "aligned", "related",
    "connected", "limited", "defined", "known", "expected", "interested",
    "prepared", "established", "expired", "retired", "focused", "tired",
    "confused", "worried", "excited", "bored",
}

MULTI_ACTION_RE = re.compile(
    r"\b(?:and\s+then|,\s*then)\s+(?:add|build|calculate|check|choose|compare|create|define|enter|find|list|make|open|pick|record|remove|run|save|score|send|set|start|stop|test|update|use|verify|write)\b",
    re.IGNORECASE,
)


def strip_markdown(text: str) -> list[str]:
    """Strip fenced code blocks, tables, markdown headings/bullets, and return candidate sentences."""
    # Remove fenced code blocks
    text = re.sub(r"```[\s\S]*?```", " ", text)
    # Remove inline code spans (preserve placeholder word so sentence length stays fair)
    text = re.sub(r"`[^`]+`", "TERM", text)
    # Remove markdown links [label](url) -> label
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    # Remove table rows and horizontal rules
    lines = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("|") or re.match(r"^[-*_]{3,}$", s):
            continue
        # Strip heading prefixes and list bullets/numbers
        s = re.sub(r"^#{1,6}\s+", "", s)
        s = re.sub(r"^(?:[-*+]|\d+\.)\s+", "", s)
        # Strip bold/italic markers
        s = re.sub(r"[*_]{1,3}", "", s)
        # Strip leading bold labels like "Purpose:"
        s = re.sub(r"^(?:Purpose|Concept|Action|Note|Warning|Caution):\s*", "", s)
        if s:
            lines.append(s)

    sentences = []
    for line in lines:
        # Split on sentence-ending punctuation
        parts = re.split(r"(?<=[.!?])\s+", line)
        for p in parts:
            p = p.strip()
            if p:
                sentences.append(p)
    return sentences


def word_count(sentence: str) -> int:
    tokens = re.findall(r"[A-Za-z0-9]+(?:['’\-][A-Za-z0-9]+)*", sentence)
    return len(tokens)


def lint_text(text: str, mode: str) -> dict:
    max_words = 20 if mode == "procedural" else 25
    sentences = strip_markdown(text)
    violations = []

    for idx, sent in enumerate(sentences, 1):
        wc = word_count(sent)
        if wc > max_words:
            violations.append({
                "sentence_index": idx,
                "rule": "max_sentence_length",
                "limit": max_words,
                "actual": wc,
                "sentence": sent,
                "fix": f"Split into shorter sentences (<= {max_words} words for {mode} text).",
            })

        lower = sent.lower()
        for phrase, repl in BANNED_REPLACEMENTS.items():
            if re.search(rf"\b{re.escape(phrase)}\b", lower):
                violations.append({
                    "sentence_index": idx,
                    "rule": "unapproved_word",
                    "word": phrase,
                    "replacement": repl,
                    "sentence": sent,
                    "fix": f"Replace '{phrase}' with '{repl}'.",
                })

        for m in PASSIVE_RE.finditer(sent):
            participle = m.group(1).lower()
            if participle not in PASSIVE_WHITELIST:
                violations.append({
                    "sentence_index": idx,
                    "rule": "passive_voice",
                    "match": m.group(0),
                    "sentence": sent,
                    "fix": "Rewrite in active voice so the actor performs the verb.",
                })

        if mode == "procedural" and MULTI_ACTION_RE.search(sent):
            violations.append({
                "sentence_index": idx,
                "rule": "one_instruction_per_sentence",
                "sentence": sent,
                "fix": "Split into separate sentences with one action each.",
            })

    return {
        "mode": mode,
        "max_words": max_words,
        "sentences_checked": len(sentences),
        "violation_count": len(violations),
        "passed": len(violations) == 0,
        "violations": violations,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Lint teach-mode text against ASD-STE100 Simplified Technical English rules."
    )
    parser.add_argument(
        "--mode",
        choices=["procedural", "descriptive"],
        default="descriptive",
        help="Sentence limit mode: procedural (<=20 words) or descriptive (<=25 words).",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="Path to a Markdown or text file to check.")
    group.add_argument("--text", help="Inline text string to check.")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()
    else:
        content = args.text

    report = lint_text(content, args.mode)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
