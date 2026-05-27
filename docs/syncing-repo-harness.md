# Syncing Vendored RepoHarness

The plugin is an independent repository, but `vendor/repo-harness` is a git subtree snapshot of:

```text
https://github.com/Conradgui/repo-harness.git
```

## Initial Import

```powershell
git remote add repo-harness https://github.com/Conradgui/repo-harness.git
git fetch repo-harness main
git subtree add --prefix vendor/repo-harness repo-harness main --squash
```

## Routine Sync

```powershell
git switch -c sync/repo-harness-YYYYMMDD
git fetch repo-harness main
git rev-parse repo-harness/main
git subtree pull --prefix vendor/repo-harness repo-harness main --squash
```

Do not edit files under `vendor/repo-harness` directly for plugin-only behavior. Put plugin behavior in root-level `scripts/`, `skills/`, `tests/`, and docs. If a vendored bug must be fixed, fix it in `Conradgui/repo-harness` first, then pull the subtree update back into this repository.

Record the synced upstream commit in `vendor/REPO_HARNESS_SOURCE.txt` before release. The file must include the upstream URL, branch, commit SHA, sync date, and the subtree prefix.

## Required Review After Sync

- Check whether `scripts/auto_issue_fix.py` still imports the vendored package correctly.
- Review `git diff HEAD~1 -- vendor/repo-harness/repo_harness/auto_issue_fix vendor/repo-harness/repo_harness/config.py vendor/repo-harness/repo_harness/provider_registry.py vendor/repo-harness/repo_harness/cli.py` for changed live-mode, provider, evidence, and maintainer-confirmation behavior.
- Check whether README or skill prompts need updated examples.
- Run focused tests and the full release checklist.
- Confirm no `.repo-harness.toml`, `.pytest-temp-*`, `.pytest_cache/`, `.venv/`, session JSON, tokens, or local path dumps were added.
