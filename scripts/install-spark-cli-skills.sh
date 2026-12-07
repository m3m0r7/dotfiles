#!/usr/bin/env bash
# Spark Desktop に付属する skill を Codex と Claude の利用先へ導入する。
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
SOURCE_ROOT="${XDG_DATA_HOME:-$HOME/.local/share}/spark-cli-skills"

if ! command -v spark >/dev/null 2>&1; then
  printf 'Spark CLI が見つかりません。Spark Desktop で Spark CLI を有効にしてから再実行してください。\n' >&2
  exit 1
fi

if [[ -L "$SOURCE_ROOT" ]] || { [[ -e "$SOURCE_ROOT" ]] && [[ ! -d "$SOURCE_ROOT" ]]; }; then
  printf 'Spark skill の導入元は通常の directory にしてください: %s\n' "$SOURCE_ROOT" >&2
  exit 1
fi

spark skill --install "$SOURCE_ROOT" --all

python3 "$SCRIPT_DIR/install-agent-skills.py" --apply \
  --source "$SOURCE_ROOT" \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills"

python3 "$SCRIPT_DIR/install-agent-skills.py" --check \
  --source "$SOURCE_ROOT" \
  --target "$HOME/.agents/skills" \
  --target "$HOME/.claude/skills" \
  --target "$HOME/.codex/skills"
