# Agent Cloud Setup

Install bundled skills into a cloud environment. Claude also receives its
global instructions. Manage Codex global instructions in Codex Cloud settings.

| Target | Instructions | Skills |
| --- | --- | --- |
| `claude` (Claude Code cloud) | `~/.claude/CLAUDE.md` | `~/.claude/skills/` (without Codex-only `agents/openai.yaml`) |
| `codex` (Codex Cloud) | Managed in Codex Cloud settings | `~/.agents/skills/` |

`AGENT_SETUP_TARGET` is required. Without it the installer exits before
changing anything. Project files and unrelated files in the destination
directories are preserved.

## Claude Code cloud

Claude Code runs the environment's setup script as root before the session
starts, and the session itself runs as root, so the `claude` target installs
into `/root/.claude/` without any user detection.

1. Open claude.ai/code and create an environment (the desktop app's
   environment picker uses the same environments).
2. Network access: **Full** is simplest and lets sessions open preview URLs.
   **Limited** with **Allow package managers** checked is safer for untrusted
   repositories; add `*.vercel.app` under allowed domains for previews.
3. Paste this as the **Setup script**:

   ```bash
   #!/bin/bash
   set -euo pipefail
   setup_dir="$(mktemp -d)"
   trap 'rm -rf -- "$setup_dir"' EXIT
   git clone --depth 1 https://github.com/ericshark/agent-cloud-setup.git "$setup_dir"
   AGENT_SETUP_TARGET=claude bash "$setup_dir/cloud-install.sh"
   # Node dependency for the Playwright skill; Chrome is preinstalled.
   (cd ~/.claude/skills/playwright-skill && npm ci --no-audit --no-fund) || true
   ```

4. Save, and make it your default environment.

The setup script runs on the first session and is then cached for about seven
days. To pick up new commits from this repository sooner, edit the setup script
(any change, such as a comment) to force a rebuild.

## Codex Cloud

Paste this prompt into the Codex environment's setup agent:

```text
Install my shared skills into this Codex Cloud environment. Preserve the global instructions I manage in Codex Cloud settings.

In the environment's Install script, replace any earlier agent-cloud-setup block with these commands after project dependency installation. Keep the existing project setup and Start skill.

    (
      set -euo pipefail
      setup_dir="$(mktemp -d)"
      trap 'rm -rf -- "$setup_dir"' EXIT
      git clone --depth 1 --branch main https://github.com/ericshark/agent-cloud-setup.git "$setup_dir"
      if [[ -e "$setup_dir/AGENTS.md" ]]; then
        echo "Expected the skills-only installer. Stopping before installation." >&2
        exit 1
      fi
      chmod 755 "$setup_dir"
      AGENT_SETUP_TARGET=codex bash "$setup_dir/cloud-install.sh"
    )

Use automatic runtime-user detection. If it is ambiguous, confirm the task's runtime user and set AGENT_SETUP_USER to that account.

Before running the complete Install script, record the runtime user's skill folders and whether their global AGENTS.md exists. If it exists, record its checksum. After the run, report the skills added, verify all bundled files under ~/.agents/skills, and confirm that the global instructions file has the same checksum or is still absent. Confirm that the Codex installer made no changes under ~/.claude and that the current run's ~/.agent-cloud-setup/install.log contains a line beginning with PASS:.

Keep the application repository unchanged and limit the installer to the bundled skills. Report the results and save the environment configuration for publication.
```

When run as root, the `codex` target looks for exactly one normal account with
an absolute home and a login shell, then installs as that user. If detection is
ambiguous or wrong, set `AGENT_SETUP_USER=<runtime-user>`.

An existing environment may still have an `AGENTS.md` from the old installer.
Review it in Codex Cloud settings before republishing. The skills installer
preserves it.

## Verify

The installer verifies automatically and writes
`~/.agent-cloud-setup/install.log` in the target user's home. To check again,
run `AGENT_SETUP_TARGET=<claude|codex> bash verify.sh` from the same checkout
as the runtime user. This compares installed bytes with the checkout. It does
not prove a fresh agent session loaded the instructions or discovered the
skills; check that inside a session.

Run `python3 test_bootstrap.py` to test both targets in temporary directories.
