#!/usr/bin/env bash
set -Eeuo pipefail
trap 'printf "Bootstrap failed at line %s\n" "$LINENO" >&2' ERR
repo_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$repo_dir/lib.sh"
resolve_target
# Explicit target paths avoid silently installing into a preparation user's home.
home="${AGENT_SETUP_HOME:-${HOME:?HOME must be set}}"
codex_home="${AGENT_SETUP_CODEX_HOME:-${CODEX_HOME:-$home/.codex}}"
printf 'Installer target=%s uid=%s HOME=%s CODEX_HOME=%s\n' "$target" "$(id -u)" "$home" "$codex_home"
[[ "$home" = /* && "$home" != / ]] || { echo "HOME must be an absolute user directory" >&2; exit 1; }
[[ "$codex_home" = /* ]] || { echo "CODEX_HOME must be absolute" >&2; exit 1; }
[[ -f "$repo_dir/AGENTS.md" && -f "$repo_dir/CLAUDE.md" && -d "$repo_dir/.agents/skills" ]]
# Preflight before changing the environment.
if find "$repo_dir/.agents" -type l -print -quit | grep -q .; then
  echo "Source skills must contain actual files, not symlinks" >&2
  exit 1
fi
install_file() {
  local source="$1" destination="$2"
  if [[ -f "$destination" ]] && cmp -s "$source" "$destination"; then return; fi
  mkdir -p "$(dirname "$destination")"
  # Replace a destination symlink itself, never write through it.
  local temporary
  temporary="$(mktemp "$(dirname "$destination")/.agent-install.XXXXXXXX")"
  cp -- "$source" "$temporary"
  chmod --reference="$source" "$temporary"
  mv -fT -- "$temporary" "$destination"
}
while IFS= read -r -d '' source && IFS= read -r -d '' destination; do
  install_file "$source" "$destination"
done < <(managed_files)
printf 'Installed %s instructions and skills.\n' "$target"

# Verify bytes, not just directory existence, before claiming success.
AGENT_SETUP_TARGET="$target" AGENT_SETUP_HOME="$home" AGENT_SETUP_CODEX_HOME="$codex_home" \
  bash "$repo_dir/verify.sh"
