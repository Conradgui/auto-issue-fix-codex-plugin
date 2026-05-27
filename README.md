# Auto Issue Fix Codex Plugin

Auto Issue Fix is a Codex plugin for turning GitHub issues into governed RepoHarness evidence, reviewed fixes, and draft PRs. The plugin carries a vendored RepoHarness snapshot under `vendor/repo-harness`, so users install this plugin repository directly without installing `repo-harness` separately.

Plugin repository:

```text
https://github.com/Conradgui/auto-issue-fix-codex-plugin.git
```

## Install

Install this repository as a Codex plugin by providing the GitHub repository URL to Codex:

```text
https://github.com/Conradgui/auto-issue-fix-codex-plugin.git
```

The plugin manifest is `.codex-plugin/plugin.json`, and the skill entrypoint is `skills/auto-issue-fix/SKILL.md`.

After install, ask Codex to use the Auto Issue Fix plugin for a dry-run preview first. Then verify setup from the target workspace:

```powershell
python <plugin-root>\scripts\doctor.py
python <plugin-root>\scripts\auto_issue_fix.py --repo owner/name --issue 123 --dry-run
```

## Usage

For local development or manual testing, install the Python dev environment first:

```powershell
uv sync
```

Start with a dry-run preview. It creates evidence but does not clone, push, or create a PR. Run the adapter from the target workspace, or pass `--workspace-root <target-workspace>` explicitly:

```powershell
python <plugin-root>\scripts\auto_issue_fix.py --repo owner/name --issue 123 --dry-run
```

Live draft PR automation may clone the repository, modify files, run tests, push a branch, and open a draft PR. Use it only after the user confirms: "I am authorized to push branches and open PRs in `owner/name`."

```powershell
python <plugin-root>\scripts\auto_issue_fix.py --repo owner/name --issue 123 --mode draft-auto --test-command "python -m pytest -q" --confirm-maintainer-access
```

Run setup diagnostics:

```powershell
python <plugin-root>\scripts\doctor.py
```

## Evidence

Evidence is written to the target workspace `.repo-harness/auto-issue-fix/<run_id>/` or to the explicit `--evidence-dir`. Standard evidence includes:

- `run-record.md`
- `run-record.json`
- `formal-report-summary.md`
- `pr-ready-fallback.md`
- `checkpoint.json`

Do not commit raw `.pytest-temp-*` directories, `.repo-harness.toml`, `.venv`, provider keys, GitHub tokens, local session JSON, or local absolute path dumps.

## Maintenance

This repository vendors RepoHarness with git subtree:

```powershell
git remote add repo-harness https://github.com/Conradgui/repo-harness.git
git subtree pull --prefix vendor/repo-harness repo-harness main --squash
```

After every sync, run the release checklist in `docs/release-checklist.md`.
