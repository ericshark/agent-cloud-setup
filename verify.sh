#!/usr/bin/env bash
set -Eeuo pipefail
repo_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$repo_dir/lib.sh"
resolve_target
home="${AGENT_SETUP_HOME:-${HOME:?HOME must be set}}"
codex_home="${AGENT_SETUP_CODEX_HOME:-${CODEX_HOME:-$home/.codex}}"
printf 'VERIFY target=%s uid=%s HOME=%s CODEX_HOME=%s\n' "$target" "$(id -u)" "$home" "$codex_home"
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
if [[ "$target" == codex && -s "$codex_home/AGENTS.override.md" ]]; then
  echo "WARNING: AGENTS.override.md takes precedence over installed AGENTS.md" >&2
fi
[[ "$failed" == 0 ]] || exit 1
printf 'PASS: %s instructions and every file in %s skills match.\n' "$target" "$count"
echo "Filesystem verification does not prove the cloud harness loaded instructions or registered skills."
