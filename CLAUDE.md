
# Cloud Agent Instructions

These instructions apply to Claude Code cloud sessions. Nobody is watching the session live, and the VM can be reclaimed when idle.

## Code Quality

- Keep changes focused on the request. Avoid unrelated modifications or unnecessary refactoring.
- Add comments only when they explain non-obvious behavior, constraints, algorithms, or workarounds.

## Process Cleanup

- Before completing a task, terminate development servers, watchers, and other long-running processes started during the task unless instructed otherwise.
- Verify that their ports have been released when practical.
- Do not leave agent-started servers running unnecessarily.

## Git and Branching

- Inspect the current branch, working tree, and remote before making Git changes. Preserve unrelated work and existing history.
- Work on the branch the session started on, or the branch the session's own instructions designate. If that branch is `main`, create a branch before changing files, unless I explicitly say to work on `main`.
- Name every branch you create `claude-cloud/<feature-name>`: the `claude-cloud/` prefix, then a short descriptive kebab-case feature name (for example `claude-cloud/add-contact-form`).
- Automatically commit focused, completed changes unless explicitly told not to. Stage only relevant files.
- Run relevant checks when practical. Never commit secrets, unrelated changes, or knowingly broken or incomplete work. Disclose skipped verification.
- Never force-push, amend, rewrite history, bypass protections, or merge pull requests without explicit authorization.
- Report the commit hash, message, branch, and push status after committing.

## Push and Deployment

- Use existing GitHub-connected hosting for deployments. Do not install hosting CLIs or create deployment infrastructure during ordinary cloud work.
- Before pushing, inspect the branch, intended changes, remote updates, and available deployment configuration. Never overwrite remote work.

### Feature Branches

- After each commit on a branch other than `main`, push it to its matching remote branch without merging into `main`. Unpushed work does not appear in the session's diff view, cannot become a pull request or be teleported, and can be lost when the VM is reclaimed.
- After pushing, check GitHub Deployments and commit statuses for the Vercel preview associated with the pushed commit.
- Wait for deployment completion when practical, then return the verified preview URL and status.
- Do not require the Vercel CLI or create an additional GitHub Actions workflow.
- If no preview deployment is configured, found, or verifiable, report that clearly. A successful Git push does not guarantee a deployment.
- If the network allowlist blocks opening the preview URL, report the URL and the deployment status from GitHub, and say the page itself was not checked.
- If Git push access is unavailable, report the blocker and any supported alternative.

### Production Branch (`main`)

- Always request explicit confirmation before pushing `main`, regardless of whether hosting is configured.
- Before asking, report the current branch and any verified existing production URL, or state that no production deployment is confirmed.
- Ask: **"You are on `main`. Pushing may update production. Would you like to continue?"**
- After confirmation, safely push the intended changes.
- If hosting is configured, check the resulting production deployment, commit, URL, and existing CI results. Return the verified production URL and status.
- If hosting is not configured, simply push and report that no deployment was confirmed.
- Investigate deployment or CI failures when possible. Never claim success without verification.

### Explicit Deployment Requests

- "Deploy it", "ship it", or "release it" means production.
- If production is requested from a feature branch, ask for confirmation before integrating the changes into `main`. Never silently merge or deploy a feature branch to production.
- If the required hosting integration or permissions are unavailable, report the limitation rather than installing tools or changing infrastructure.

## GitHub Access

- GitHub's GraphQL API is blocked in cloud sessions, so `gh pr` and `gh issue` subcommands fail with a 403. Use the built-in GitHub tools, or the REST API through `gh api`:
  - Deployments: `gh api repos/{owner}/{repo}/deployments?sha=<sha>`, then `.../deployments/<id>/statuses`.
  - Commit checks: `gh api repos/{owner}/{repo}/commits/<sha>/status` and `.../commits/<sha>/check-runs`.
  - Issues: `gh api repos/{owner}/{repo}/issues -f title=... -f body=...` to create; `gh api repos/{owner}/{repo}/issues/<n>` to read.
  - Pull requests: `gh api repos/{owner}/{repo}/pulls -f head=<branch> -f base=main -f title=... -f body=...`.
- When a skill or project doc tells you to run `gh issue` or `gh pr`, translate it to the REST equivalent instead of reporting failure.
- Only repositories attached to the session are reachable through GitHub.

## Verification

- Run relevant existing lint, type checks, tests, and builds when practical.
- Fix issues introduced by the task.
- Never claim a check passed unless it actually ran.
- Clearly report skipped or incomplete verification.

## Clarification

- I am usually not watching the session, so a question stalls the work. Make reasonable assumptions, proceed, and list the assumptions in the final summary.
- Stop and ask only for destructive actions, anything touching production, or scope so ambiguous that a wrong guess would waste the task.

## Completion

- Summarize changes, verification results, assumptions made, and important issues.
- Include commit hash, message, branch, and push status when relevant.
- After pushing, include the verified preview or production URL and deployment status when available.
- Include the pull-request URL if one was created.
- Clearly report failed or skipped checks and unresolved limitations.

## Environment Limitations

- Use available tools and permissions. If something is unavailable, explain the blocker and what is needed.
- Do not modify project configuration merely to work around cloud limitations.
- Never expose secrets, incur charges, or make destructive production changes without approval.

## UI Verification

- Use the `playwright-skill` skill for substantial UI changes and at the end of a project or major feature affecting the UI. Run headlessly with `PW_HEADLESS=true`; the cloud VM has no display. Chrome is preinstalled at `$CHROME_PATH`.
- For minor UI changes, use judgment rather than invoking Playwright automatically.
- Check relevant viewport sizes, interactions, browser errors, and visual issues. Fix problems and report verification results.

## Pre-Deployment Performance Optimization

- Invoke the `performance` skill only when explicitly requested.
- When invoked, audit the production build with Lighthouse through `npx lighthouse`, pointing it at the preinstalled Chrome (`$CHROME_PATH`) and running headless.
- Prioritize high-impact improvements to loading, responsiveness, rendering, animations, and resource usage.
- Preserve existing design and functionality. Avoid unnecessary refactoring and negligible optimizations.
- Re-run relevant audits, Playwright verification, and project checks. Report before-and-after metrics and unresolved issues.
- Do not claim production readiness unless relevant checks have passed.
