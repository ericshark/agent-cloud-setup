# Shared by bootstrap.sh and verify.sh so install and verification always agree
# on which files each target owns. Source after setting repo_dir, home and
# codex_home.

resolve_target() {
  case "${AGENT_SETUP_TARGET:-}" in
    claude|codex) target="$AGENT_SETUP_TARGET" ;;
    *)
      echo "Set AGENT_SETUP_TARGET to claude or codex (got '${AGENT_SETUP_TARGET:-}')." >&2
      return 1
      ;;
  esac
}

# Prints NUL-separated "source destination" pairs for the selected target.
# Claude gets CLAUDE.md and ~/.claude/skills; Codex gets AGENTS.md and
# ~/.agents/skills. Neither receives the other's files.
managed_files() {
  local skills="$repo_dir/.agents/skills" source relative
  if [[ "$target" == claude ]]; then
    printf '%s\0%s\0' "$repo_dir/CLAUDE.md" "$home/.claude/CLAUDE.md"
    while IFS= read -r -d '' source; do
      relative="${source#"$skills/"}"
      printf '%s\0%s\0' "$source" "$home/.claude/skills/$relative"
    # agents/openai.yaml is Codex UI metadata that Claude never reads.
    done < <(find "$skills" -type f ! -path '*/agents/openai.yaml' -print0 | sort -z)
  else
    printf '%s\0%s\0' "$repo_dir/AGENTS.md" "$codex_home/AGENTS.md"
    while IFS= read -r -d '' source; do
      relative="${source#"$skills/"}"
      printf '%s\0%s\0' "$source" "$home/.agents/skills/$relative"
    done < <(find "$skills" -type f -print0 | sort -z)
  fi
}
