#!/usr/bin/env bash
# skill の構造、token budget、同梱 shell script を検証する。
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
REPOSITORY_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd -P)"
SOURCE_ROOT="${REPOSITORY_ROOT}/.agents/.private"
TARGET_ROOT="${REPOSITORY_ROOT}/.agents/skills"
MAX_SKILL_LINES=120
MAX_SKILL_CHARS=4000
MAX_DESCRIPTION_CHARS=300
SOURCE_ONLY=false

if (($# > 1)) || { (($# == 1)) && [[ "$1" != '--source-only' ]]; }; then
  printf 'usage: %s [--source-only]\n' "$0" >&2
  exit 1
fi
if (($# == 1)); then
  SOURCE_ONLY=true
fi

if ! command -v iconv >/dev/null 2>&1; then
  printf 'UTF-8 の文字数検査に iconv が必要です。\n' >&2
  exit 1
fi

utf8_char_count() {
  local byte_count
  byte_count="$(iconv -f UTF-8 -t UTF-32LE | wc -c)" || return 1
  printf '%d' "$((byte_count / 4))"
}

if [[ ! -d "$SOURCE_ROOT" ]] || [[ -L "$SOURCE_ROOT" ]]; then
  printf 'skill source が通常 directory ではありません: %s\n' "$SOURCE_ROOT" >&2
  exit 1
fi

if [[ "$SOURCE_ONLY" == false ]] && { [[ ! -d "$TARGET_ROOT" ]] || [[ -L "$TARGET_ROOT" ]]; }; then
  printf 'agent discovery copy が通常 directory ではありません: %s\n' "$TARGET_ROOT" >&2
  exit 1
fi

SKILL_COUNT=0
TOTAL_LINES=0
TOTAL_CHARS=0

while IFS= read -r skill_directory; do
  skill_name="$(basename -- "$skill_directory")"
  skill_file="${skill_directory}/SKILL.md"
  metadata_file="${skill_directory}/agents/openai.yaml"

  if [[ ! -f "$skill_file" ]] || [[ -L "$skill_file" ]]; then
    printf 'SKILL.md が通常 file ではありません: %s\n' "$skill_file" >&2
    exit 1
  fi

  frontmatter_name="$(sed -n '2s/^name: //p' "$skill_file")"
  description="$(sed -n '3s/^description: //p' "$skill_file")"
  closing_marker="$(sed -n '4p' "$skill_file")"

  if [[ "$(sed -n '1p' "$skill_file")" != '---' ]] || [[ "$closing_marker" != '---' ]]; then
    printf 'frontmatter は name と description の 2 field に限定してください: %s\n' "$skill_file" >&2
    exit 1
  fi

  if [[ "$frontmatter_name" != "$skill_name" ]] || [[ ! "$frontmatter_name" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
    printf 'skill name と directory 名が一致しません: %s\n' "$skill_file" >&2
    exit 1
  fi

  description_chars="$(printf '%s' "$description" | utf8_char_count)"
  if [[ -z "$description" ]] || (( description_chars > MAX_DESCRIPTION_CHARS )); then
    printf 'description が空、または %d 文字を超えています: %s\n' "$MAX_DESCRIPTION_CHARS" "$skill_file" >&2
    exit 1
  fi

  if [[ ! -f "$metadata_file" ]] || [[ -L "$metadata_file" ]]; then
    printf 'agents/openai.yaml が通常 file ではありません: %s\n' "$metadata_file" >&2
    exit 1
  fi

  short_description="$(sed -n 's/^  short_description: "\(.*\)"$/\1/p' "$metadata_file")"
  default_prompt="$(sed -n 's/^  default_prompt: "\(.*\)"$/\1/p' "$metadata_file")"

  short_description_chars="$(printf '%s' "$short_description" | utf8_char_count)"
  if ((short_description_chars < 25 || short_description_chars > 64)); then
    printf 'short_description は 25〜64 文字にしてください: %s\n' "$metadata_file" >&2
    exit 1
  fi

  if [[ "$default_prompt" != *"\$${skill_name}"* ]]; then
    printf 'default_prompt が $%s を参照していません: %s\n' "$skill_name" "$metadata_file" >&2
    exit 1
  fi

  if [[ "$SOURCE_ONLY" == false ]]; then
    if [[ ! -d "${TARGET_ROOT}/${skill_name}" ]] || [[ -L "${TARGET_ROOT}/${skill_name}" ]]; then
      printf 'agent discovery copy がありません: %s\n' "$skill_name" >&2
      exit 1
    fi

    if ! diff -qr "$skill_directory" "${TARGET_ROOT}/${skill_name}" >/dev/null; then
      printf '共有正本と agent discovery copy が一致しません: %s\n' "$skill_name" >&2
      exit 1
    fi
  fi

  line_count="$(wc -l <"$skill_file" | tr -d ' ')"
  if ((line_count > MAX_SKILL_LINES)); then
    printf 'SKILL.md が %d 行を超えています (%d): %s\n' "$MAX_SKILL_LINES" "$line_count" "$skill_file" >&2
    exit 1
  fi

  char_count="$(utf8_char_count <"$skill_file")"
  if ((char_count > MAX_SKILL_CHARS)); then
    printf 'SKILL.md が %d 文字を超えています (%d): %s\n' "$MAX_SKILL_CHARS" "$char_count" "$skill_file" >&2
    exit 1
  fi

  SKILL_COUNT=$((SKILL_COUNT + 1))
  TOTAL_LINES=$((TOTAL_LINES + line_count))
  TOTAL_CHARS=$((TOTAL_CHARS + char_count))
done < <(find "$SOURCE_ROOT" -mindepth 1 -maxdepth 1 -type d -print | sort)

if ((SKILL_COUNT == 0)); then
  printf '検証対象の skill がありません: %s\n' "$SOURCE_ROOT" >&2
  exit 1
fi

if [[ "$SOURCE_ONLY" == false ]]; then
  while IFS= read -r target_entry; do
    target_name="$(basename -- "$target_entry")"
    if [[ "$target_name" == '.gitkeep' ]] || [[ "$target_name" == '.DS_Store' ]]; then
      continue
    fi
    if [[ ! -d "${SOURCE_ROOT}/${target_name}" ]] || [[ ! -d "$target_entry" ]]; then
      printf 'agent discovery copy に未管理の内容があります: %s\n' "$target_name" >&2
      exit 1
    fi
  done < <(find "$TARGET_ROOT" -mindepth 1 -maxdepth 1 -print | sort)
fi

while IFS= read -r shell_script; do
  bash -n "$shell_script"
done < <(find "$SOURCE_ROOT" -type f -name '*.sh' -print | sort)

# 公開前の文字列検査。値を CI ログに再表示しない。
if ! command -v rg >/dev/null 2>&1; then
  printf '公開文字列の検査に rg が必要です。\n' >&2
  exit 1
fi

set +e
sensitive_files="$(rg --hidden --no-ignore -l -P \
  -e '/(Users|home)/[^/[:space:]]+/' \
  -e '(?i)\b(?:ghp_[a-z0-9]{20,}|sk-[a-z0-9_-]{20,}|AKIA[0-9A-Z]{16})\b' \
  -e '-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----' \
  -e '(?i)\b[A-Z0-9._%+-]+@(?!example\.(?:com|org|net)\b)[A-Z0-9.-]+\.[A-Z]{2,}\b' \
  "$SOURCE_ROOT")"
scan_status=$?
set -e

if ((scan_status > 1)); then
  printf '公開文字列の検査に失敗しました。\n' >&2
  exit 1
fi
if ((scan_status == 0)); then
  printf '公開できない可能性がある内容を含むファイル:\n%s\n' "$sensitive_files" >&2
  exit 1
fi

printf 'skills=%d total_skill_lines=%d total_skill_chars=%d max_skill_lines=%d max_skill_chars=%d\n' \
  "$SKILL_COUNT" "$TOTAL_LINES" "$TOTAL_CHARS" "$MAX_SKILL_LINES" "$MAX_SKILL_CHARS"
