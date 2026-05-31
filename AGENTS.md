# AGENTS.md

## Cursor Cloud specific instructions

This repository currently contains only `README.md` and this setup guide. There is no application code, package manifest, dependency lockfile, test suite, build step, or service entry point on the `main` branch.

Current development environment setup:
- No dependencies need to be installed.
- No application services can be started from this branch.
- No automated tests, lint checks, or build commands are configured.

Useful verification commands:
- `git ls-tree -r --name-only HEAD`
- `rg --files -g '!*git*'`

When application code is added, update this section with the exact commands needed to install dependencies, run the app, build, lint, test, and satisfy any external service requirements.
