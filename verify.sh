#!/usr/bin/env bash
set -Eeuo pipefail
repo_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$repo_dir/lib.sh"
resolve_target
home="${AGENT_SETUP_HOME:-${HOME:?HOME must be set}}"
printf 'VERIFY target=%s uid=%s HOME=%s\n' "$target" "$(id -u)" "$home"
failed=0
count=0
for skill in "$repo_dir"/.agents/skills/*; do
  [[ -f "$skill/SKILL.md" ]] || { echo "Invalid skill source: $skill" >&2; exit 1; }
  count=$((count + 1))
done
while IFS= read -r -d '' source && IFS= read -r -d '' destination; do
  if [[ ! -r "$destination" ]] || ! cmp -s "$source" "$destination"; then
    printf 'MISSING/DIFFERENT/UNREADABLE: %s\n' "$destination" >&2
    failed=1
  fi
done < <(managed_files)
[[ "$failed" == 0 ]] || exit 1
managed_content="every file in $count skills"
if [[ "$target" == claude ]]; then
  managed_content="CLAUDE.md and $managed_content"
fi
printf 'PASS: %s verified %s.\n' "$target" "$managed_content"
