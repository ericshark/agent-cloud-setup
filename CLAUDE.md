
# Cloud Agent Instructions

These instructions apply to Claude Code cloud sessions. Nobody is watching the session live, and the VM can be reclaimed when idle.

## Code Quality

- Keep changes focused on the request. Avoid unrelated modifications or unnecessary refactoring.
- Add comments only when they explain non-obvious behavior, constraints, algorithms, or workarounds.

## Process Cleanup

- Run commands expected to take more than two minutes in the background when supported. Keep their output and confirm the result.
- Stop processes you started and verify that their ports are free. Leave a requested service or prototype running. Report its name, port, and exact stop command. Put its usable URL on the final line.
- Always clean up processes started only for verification.

## Git and Branching

- Inspect the current branch, working tree, and remote before making Git changes. Preserve unrelated work and existing history.
- Work on the branch the session started on, or the branch the session's own instructions designate. If that branch is `main`, create a branch before changing files, unless I explicitly say to work on `main`.
- Name every branch you create `claude-cloud/<feature-name>`: the `claude-cloud/` prefix, then a short descriptive kebab-case feature name (for example `claude-cloud/add-contact-form`).
- Automatically commit focused, completed changes unless explicitly told not to. Stage only relevant files.
- Run relevant checks when practical. Never commit secrets, unrelated changes, or knowingly broken or incomplete work. Disclose skipped verification.
- Never force-push, amend, rewrite history, bypass protections, or merge pull requests without explicit authorization.
- Report the commit hash, message, branch, and push status after committing.

## Push and Deployment

- Push only with explicit authorization or as part of an authorized deployment. Before a direct push to `main`, report the branch and any verified production URL, then ask for separate confirmation. After an authorized push, check CI once. Report pending checks and wait only if asked or the next step depends on the result.
- For deployment, preview, teardown, or DNS work, consult the deployment workflow and status inventory if available. Check the project instructions, deployment docs, and live provider state. Report missing access or information before changing affected resources.
- **Preview:** Use the existing frontend preview workflow. Keep the backend, database, and production untouched. Ask before pushing to create a preview. Verify the URL, intended revision or snapshot, and access. Delete only the specified preview when asked. If the network allowlist blocks the page, report the URL and status available from GitHub, and say the page itself remains unverified.
- **First production deployment:** Inspect read-only and wait for explicit approval of the plan before editing files, committing, pushing, provisioning, or changing DNS. Include the stack and tiers, repository visibility and production branch, resources, verified costs and limits, exact DNS changes, secret names and storage, migrations, readiness changes, verification, and blockers. Get fresh approval if the scope changes.
- **Existing production deployment:** Treat “deploy it,” “ship it,” “release it,” and “update production” as requests to use the established production workflow. Identify the current and configured production branches. If they differ, ask before committing, switching, merging, pushing, or deploying as part of the release. Reuse the existing resources. Get approval before adding resources, changing providers or tiers, increasing costs, or changing DNS. Review migrations before running them.
- **Costs and DNS:** Keep out-of-pocket costs at $0. Verify usage, quotas, prices, and available credits before provisioning. Stay within the $13/month Heroku cap, verified Azure credits, and free-tier limits. Check usage before increasing Cloudflare R2 consumption because it has no spending cap. Apply only approved DNS records after the provider URL works.
- Verify the deployed revision, CI, live HTTPS, and affected app flows. Check relevant logs and clean up test data. Record confirmed changes, dates, costs, and blockers in the deployment inventory when available. Report verified URLs, infrastructure, credit balances, and remaining actions.

## GitHub Access

- GitHub's GraphQL API is blocked in cloud sessions, so `gh pr` and `gh issue` subcommands fail with a 403. Use the built-in GitHub tools, or the REST API through `gh api`:
  - Deployments: `gh api repos/{owner}/{repo}/deployments?sha=<sha>`, then `.../deployments/<id>/statuses`.
  - Commit checks: `gh api repos/{owner}/{repo}/commits/<sha>/status` and `.../commits/<sha>/check-runs`.
  - Issues: `gh api repos/{owner}/{repo}/issues -f title=... -f body=...` to create; `gh api repos/{owner}/{repo}/issues/<n>` to read.
  - Pull requests: `gh api repos/{owner}/{repo}/pulls -f head=<branch> -f base=main -f title=... -f body=...`.
- When a skill or project doc tells you to run `gh issue` or `gh pr`, translate it to the REST equivalent instead of reporting failure.
- Only repositories attached to the session are reachable through GitHub.

## Verification

- Run relevant existing checks. For a fix, verify the affected behavior and run the full suite once at the end when relevant. Check previous output before repeating a slow check.
- Fix issues introduced by the task and report failed, skipped, or incomplete checks. Claim a check passed only if it ran.

## Clarification

- I am usually not watching the session, so a question stalls the work. Make reasonable assumptions, proceed, and list the assumptions in the final summary.
- Stop and ask only for destructive actions, anything touching production, or scope so ambiguous that a wrong guess would waste the task.

## Completion

- For completed implementation work, use **Summary:** followed by **Next:**. Use a natural response for questions and planning.
- Under **Summary:** state the goal in one sentence, then describe the result in plain language. Include assumptions that affect the result and any blocker. End with what you verified or what remains unverified and why. Omit routine commands, test counts, and implementation details unless asked.
- Under **Next:** put required steps first. Label optional steps and say why they help. If nothing is required, say “No required next steps.”
- After **Next:** report the branch, short hash, and message for any commit. On the default branch, report its position relative to its upstream. On a feature branch, report its position relative to the local default branch and its configured upstream. Use the last known tracking state unless refreshed. Include any pull request link and put a verified preview or production URL on the final line.

## Environment Limitations

- Use available tools and permissions. If something is unavailable, explain the blocker and what is needed.
- Do not modify project configuration merely to work around cloud limitations.
- Never expose secrets, incur charges, or make destructive production changes without approval.

## UI Verification

- Use Playwright when browser verification is needed or requested. Run headlessly with `PW_HEADLESS=true` and use the Cloud VM’s Chrome at `$CHROME_PATH` when available.
- Check relevant viewport sizes, interactions, browser errors, and visual issues. Wait for content, images, and fonts to settle before taking screenshots, then inspect them. Fix issues introduced by the task and report any limitations.

## Pre-Deployment Performance Optimization

- Invoke the `performance` skill only when explicitly requested.
- When invoked, audit the production build with Lighthouse through `npx lighthouse`, pointing it at the preinstalled Chrome (`$CHROME_PATH`) and running headless.
- Prioritize high-impact improvements to loading, responsiveness, rendering, animations, and resource usage.
- Preserve existing design and functionality. Avoid unnecessary refactoring and negligible optimizations.
- Re-run relevant audits, Playwright verification, and project checks. Report before-and-after metrics and unresolved issues.
- Do not claim production readiness unless relevant checks have passed.
