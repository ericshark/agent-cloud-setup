"""Exercise the local installer with temporary homes and simulated accounts."""

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / ".agents/skills"
SKILL_FILES = [p for p in SKILLS.rglob("*") if p.is_file()]
CODEX_ONLY = "agents/openai.yaml"


def expected_files(target, home):
    """Map each installed path to its source for one target."""
    if target == "codex":
        files = {
            home / ".agents/skills" / source.relative_to(SKILLS): source
            for source in SKILL_FILES
        }
    else:
        files = {home / ".claude/CLAUDE.md": ROOT / "CLAUDE.md"}
        for source in SKILL_FILES:
            if not source.as_posix().endswith(CODEX_ONLY):
                files[home / ".claude/skills" / source.relative_to(SKILLS)] = source
    return files


with TemporaryDirectory(prefix="agent-setup-test-") as tmp:
    base = Path(tmp)
    commands = base / "bin"
    commands.mkdir()
    env = {**os.environ, "PATH": f"{commands}:{os.environ['PATH']}"}
    for name in ("CODEX_HOME", "AGENT_SETUP_HOME",
                 "AGENT_SETUP_USER", "AGENT_SETUP_TARGET", "TEST_AS_RUNTIME",
                 "TEST_ROOT"):
        env.pop(name, None)

    def stub(name, body):
        path = commands / name
        path.write_text("#!/bin/bash\n" + body)
        path.chmod(0o755)

    # TEST_ROOT=1 simulates a root-run setup step; runuser flips to the runtime user.
    stub("id", """
as_root=0
[[ "${TEST_ROOT:-}" == 1 && "${TEST_AS_RUNTIME:-}" != 1 ]] && as_root=1
if [[ "$1" == -un ]]; then (( as_root )) && echo root || echo runtime
else (( as_root )) && echo 0 || echo 1000
fi
""")
    stub("getent", """
[[ "$1" == passwd ]] || exit 2
root_line="root:x:0:0::$TEST_ROOT_HOME:/bin/bash"
runtime_line="runtime:x:1000:1000::$TEST_RUNTIME_HOME:/bin/bash"
case "${2:-}" in
  "") printf '%s\\n%s\\n' "$root_line" "$runtime_line" ;;
  root) echo "$root_line" ;;
  runtime) echo "$runtime_line" ;;
  *) exit 2 ;;
esac
""")
    stub("runuser", """
[[ "$1 $2 $3" == '-u runtime --' ]] || exit 2
shift 3
export TEST_AS_RUNTIME=1
exec "$@"
""")

    def fresh_homes(label):
        runtime, root = base / label / "runtime", base / label / "root"
        runtime.mkdir(parents=True)
        root.mkdir(parents=True)
        return runtime, root

    def run(script, expected=0, **overrides):
        result = subprocess.run(
            ["bash", str(ROOT / script)], env={**env, **overrides},
            text=True, capture_output=True,
        )
        assert result.returncode == expected, result.stdout + result.stderr
        return result

    def assert_installed(files):
        for dest, source in files.items():
            assert dest.read_bytes() == source.read_bytes(), dest

    def assert_absent(home, *relatives):
        for relative in relatives:
            assert not (home / relative).exists(), home / relative

    # A missing or unknown target installs nothing.
    runtime, root = fresh_homes("no-target")
    homes = {"TEST_RUNTIME_HOME": str(runtime), "TEST_ROOT_HOME": str(root)}
    run("cloud-install.sh", expected=1, **homes)
    run("cloud-install.sh", expected=1, AGENT_SETUP_TARGET="both", **homes)
    assert not any(runtime.iterdir()) and not any(root.iterdir())

    # Codex installs into a clean home without creating an instructions file.
    runtime, root = fresh_homes("codex-clean")
    homes = {"TEST_RUNTIME_HOME": str(runtime), "TEST_ROOT_HOME": str(root)}
    run("cloud-install.sh", AGENT_SETUP_TARGET="codex", **homes)
    assert_installed(expected_files("codex", runtime))
    assert_absent(runtime, ".claude", ".codex")

    # Codex preserves any instructions and unrelated skills already present.
    runtime, root = fresh_homes("codex")
    homes = {"TEST_RUNTIME_HOME": str(runtime), "TEST_ROOT_HOME": str(root)}
    unrelated = runtime / ".agents/skills/unrelated/SKILL.md"
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text("preserve")
    (runtime / ".codex").mkdir()
    instructions = runtime / ".codex/AGENTS.md"
    instructions.write_text("settings-managed instructions")
    custom_codex_home = runtime / "custom-codex"
    custom_codex_home.mkdir()
    custom_instructions = custom_codex_home / "AGENTS.md"
    custom_instructions.write_text("custom Codex instructions")
    homes["CODEX_HOME"] = str(custom_codex_home)
    run("cloud-install.sh", AGENT_SETUP_TARGET="codex", **homes)
    codex_files = expected_files("codex", runtime)
    assert_installed(codex_files)
    assert unrelated.read_text() == "preserve"
    assert_absent(runtime, ".claude")

    # Repeat install as root: detects the runtime account, rewrites nothing.
    for path in codex_files:
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
    run("cloud-install.sh", AGENT_SETUP_TARGET="codex", TEST_ROOT="1", **homes)
    assert all(p.stat().st_mtime_ns == 1_000_000_000 for p in codex_files)
    assert_absent(root, ".codex", ".agents", ".claude")
    assert instructions.read_text() == "settings-managed instructions"
    assert custom_instructions.read_text() == "custom Codex instructions"

    # Verification catches missing or changed support files.
    support = next(path for path in codex_files if path.name != "SKILL.md")
    support.unlink()
    run("verify.sh", expected=1, AGENT_SETUP_TARGET="codex", HOME=str(runtime))
    support.write_text("mismatch")
    run("verify.sh", expected=1, AGENT_SETUP_TARGET="codex", HOME=str(runtime))
    run("cloud-install.sh", AGENT_SETUP_TARGET="codex", TEST_ROOT="1",
        AGENT_SETUP_USER="runtime", **homes)
    assert_installed(codex_files)
    assert instructions.read_text() == "settings-managed instructions"
    assert custom_instructions.read_text() == "custom Codex instructions"
    log = (runtime / ".agent-cloud-setup/install.log").read_text()
    assert "Target=codex runtime user=runtime" in log
    assert any(line.startswith("PASS: codex verified ") for line in log.splitlines())

    # Claude as root (how Claude Code cloud runs setup): installs into root's
    # home with no user detection, and never writes Codex files.
    runtime, root = fresh_homes("claude-root")
    homes = {"TEST_RUNTIME_HOME": str(runtime), "TEST_ROOT_HOME": str(root)}
    run("cloud-install.sh", AGENT_SETUP_TARGET="claude", TEST_ROOT="1", **homes)
    claude_files = expected_files("claude", root)
    assert_installed(claude_files)
    assert_absent(root, ".codex", ".agents")
    assert not list((root / ".claude/skills").rglob("openai.yaml"))
    assert not any(runtime.iterdir())
    assert "Target=claude runtime user=root" in (
        root / ".agent-cloud-setup/install.log").read_text()

    # Claude as a normal user installs into that user's home.
    runtime, root = fresh_homes("claude-user")
    homes = {"TEST_RUNTIME_HOME": str(runtime), "TEST_ROOT_HOME": str(root)}
    run("cloud-install.sh", AGENT_SETUP_TARGET="claude", **homes)
    assert_installed(expected_files("claude", runtime))
    assert_absent(runtime, ".codex", ".agents")
    (runtime / ".claude/CLAUDE.md").write_text("mismatch")
    run("verify.sh", expected=1, AGENT_SETUP_TARGET="claude", HOME=str(runtime))

print("PASS: target required; codex and claude install only their own files; "
      "repeat install, root handling, verification failure and user override")
