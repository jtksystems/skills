#!/usr/bin/env bash
# Symlink skills from this repo into an agent's skills directory.
# Usage: ./install.sh [skill-name ...]   (no arguments lists what is available)
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$REPO/skills"
DEST="${SKILLS_DIR:-$HOME/.claude/skills}"

available() { find "$SRC" -maxdepth 1 -mindepth 1 -type d -exec basename {} \; | sort; }

if [ $# -eq 0 ]; then
  echo "Available skills:"
  available | sed 's/^/  /'
  echo
  echo "Install with: $0 <skill-name> [...]"
  echo "Destination:  $DEST   (override with SKILLS_DIR)"
  exit 0
fi

mkdir -p "$DEST"
for name in "$@"; do
  if [ ! -d "$SRC/$name" ]; then
    echo "skip: no skill named '$name'. Run with no arguments to list them." >&2
    continue
  fi
  target="$DEST/$name"
  if [ -L "$target" ]; then
    rm "$target"
  elif [ -e "$target" ]; then
    # Never clobber a real directory. It could be someone else's work.
    echo "skip: $target already exists and is not a symlink. Move it aside first." >&2
    continue
  fi
  ln -s "$SRC/$name" "$target"
  echo "linked: $name -> $target"
done

echo
echo "Restart your agent. Skills are read once at session start."
