#!/usr/bin/env bash
# Install the aios-update skill into an AIS-OS folder (Claude Code, plus Codex if it has .agents/).
#   ./install.sh /path/to/your/AIS-OS
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
target="${1:?usage: ./install.sh /path/to/your/AIS-OS}"
[ -d "$target" ] || { echo "no folder: $target" >&2; exit 1; }
for dir in .claude/skills .agents/skills; do
  if [ "$dir" = ".claude/skills" ] || [ -d "$target/.agents" ]; then
    mkdir -p "$target/$dir"
    rm -rf "$target/$dir/aios-update"
    cp -R "$here/skills/aios-update" "$target/$dir/aios-update"
    chmod +x "$target/$dir/aios-update/scripts/aios-update"
    echo "installed: $target/$dir/aios-update"
  fi
done
echo "Next: open your AIS-OS in Claude Code (or Codex) and say: update my AIS-OS"
