# Agent Cloud Setup

Install my global agent instructions and bundled skills into a cloud
environment. Each agent gets only its own files:

| Target | Instructions | Skills |
| --- | --- | --- |
| `claude` (Claude Code cloud) | `~/.claude/CLAUDE.md` | `~/.claude/skills/` (without Codex-only `agents/openai.yaml`) |
| `codex` (Codex Cloud) | `$CODEX_HOME/AGENTS.md` (defaults to `~/.codex/AGENTS.md`) | `~/.agents/skills/` |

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
Install my shared global agent instructions and skills into this Codex Cloud environment.

Repository: https://github.com/ericshark/agent-cloud-setup

Add the following commands to the environment's **Install script**, after the existing project dependency installation. If an earlier version of these commands is already present, replace it:

    set -euo pipefail
    setup_dir="$(mktemp -d)"
    trap 'rm -rf -- "$setup_dir"' EXIT
    git clone --depth 1 https://github.com/ericshark/agent-cloud-setup.git "$setup_dir"
    chmod 755 "$setup_dir"
    AGENT_SETUP_TARGET=codex bash "$setup_dir/cloud-install.sh"

Preserve the existing project setup and Start skill.

Execute the complete Install script and verify:
- Global `AGENTS.md` is installed for the correct runtime user, and no `~/.claude` files were installed.
- Every bundled skill and its supporting files pass verification under `~/.agents/skills`.
- The installation log at `~/.agent-cloud-setup/install.log` ends with the PASS line.

Use automatic runtime-user detection. If ambiguous, identify the correct runtime user and set `AGENT_SETUP_USER`.

Do not modify the application repository or install unrelated tools.

Report the results and save the environment configuration for publication.
```

When run as root, the `codex` target looks for exactly one normal account with
an absolute home and a login shell, then installs as that user. If detection is
ambiguous or wrong, set `AGENT_SETUP_USER=<runtime-user>`.

## Verify

The installer verifies automatically and writes
`~/.agent-cloud-setup/install.log` in the target user's home. To check again,
run `AGENT_SETUP_TARGET=<claude|codex> bash verify.sh` from the same checkout
as the runtime user. This compares installed bytes with the checkout. It does
not prove a fresh agent session loaded the instructions or discovered the
skills; check that inside a session.

Run `python3 test_bootstrap.py` to test both targets in temporary directories.
