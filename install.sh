#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.claude/skills ~/.claude/agents

link() {
  local src="$1" dst="$2"
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    echo "skip   $dst (already exists)"
  else
    ln -s "$src" "$dst"
    echo "linked $dst"
  fi
}

for s in "$repo"/skills/*/; do
  link "${s%/}" ~/.claude/skills/"$(basename "$s")"
done
for a in "$repo"/agents/*.md; do
  link "$a" ~/.claude/agents/"$(basename "$a")"
done
