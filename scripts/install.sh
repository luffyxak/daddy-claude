#!/usr/bin/env sh
# Copy daddy-claude skills into a skills directory that your agent reads.
#
#   scripts/install.sh                 # ~/.claude/skills   (Claude Code, all projects)
#   scripts/install.sh --project       # ./.claude/skills   (Claude Code, this project only)
#   scripts/install.sh --agents        # ~/.agents/skills   (tools that read the shared location)
#   scripts/install.sh --dir PATH      # any other skills directory
#   scripts/install.sh --only luffy,verify
#
# Existing skills with the same name are replaced. Nothing outside the target directory is touched.
set -eu

here=$(cd "$(dirname "$0")/.." && pwd)
target="$HOME/.claude/skills"
only=""

while [ $# -gt 0 ]; do
  case "$1" in
    --project) target="$(pwd)/.claude/skills" ;;
    --agents) target="$HOME/.agents/skills" ;;
    --dir) shift; target="${1:?--dir needs a path}" ;;
    --only) shift; only="${1:?--only needs a comma-separated list}" ;;
    -h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

mkdir -p "$target"
count=0
for skill in "$here"/skills/*/; do
  name=$(basename "$skill")
  if [ -n "$only" ]; then
    case ",$only," in *",$name,"*) ;; *) continue ;; esac
  fi
  rm -rf "${target:?}/$name"
  cp -R "$skill" "$target/$name"
  count=$((count + 1))
done

echo "Installed $count skill(s) into $target"
[ "$count" -gt 0 ] || { echo "No skills matched." >&2; exit 1; }
