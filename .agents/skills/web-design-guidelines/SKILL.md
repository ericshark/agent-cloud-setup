---
name: web-design-guidelines
description: Audit selected frontend code for accessibility and usability using Vercel's Web Interface Guidelines.
---

# UI audit

Identify the files, glob, or interface the user wants reviewed. If the scope is unclear, ask for a route or file pattern.

Retrieve [Vercel's current review rules](https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md) using the available web or HTTP tool. If the rules cannot be retrieved, report that the guidelines audit is blocked.

Read the relevant code and compare it with the rules. Report actionable findings with file paths, line numbers, and brief fixes. Say when the review found no issues. Edit files only when the user asks for changes.
