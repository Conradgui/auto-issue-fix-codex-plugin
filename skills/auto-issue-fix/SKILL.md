---
name: auto-issue-fix
description: Use when the user asks Codex to preview or run a governed Auto Issue Fix workflow for a GitHub issue, including dry-run evidence, review-gated execution, or draft PR automation.
---

# Auto Issue Fix

Use this skill to run the plugin adapter in `scripts/auto_issue_fix.py`. The adapter uses the vendored RepoHarness snapshot in `vendor/repo-harness`; do not call a globally installed `repo-harness` binary for this plugin workflow.

## Default Flow

1. Prefer a dry-run evidence preview first:

```powershell
python scripts/auto_issue_fix.py --repo owner/name --issue 123 --dry-run
```

2. For live execution, require explicit maintainer authorization:

```powershell
python scripts/auto_issue_fix.py --repo owner/name --issue 123 --mode draft-auto --test-command "python -m pytest -q" --confirm-maintainer-access
```

3. Run diagnostics when setup is unclear:

```powershell
python scripts/doctor.py
```

## Safety Rules

- Never run live mode against a repository unless the user confirms they maintain it or are explicitly authorized to push branches and open PRs.
- Keep `--dry-run` for preview-only workflows; dry-run creates evidence without clone, push, or PR side effects.
- Live `draft-auto` must include `--confirm-maintainer-access`.
- Evidence belongs in the target workspace `.repo-harness/auto-issue-fix/<run_id>/` or the explicit `--evidence-dir`, not in the plugin installation directory.
- Do not commit `.repo-harness.toml`, `.pytest-temp-*`, `.pytest_cache/`, `.venv/`, local session JSON, provider keys, GitHub tokens, or absolute local path dumps.

## Expected Outputs

Auto Issue Fix writes standard evidence files such as:

- `run-record.md`
- `run-record.json`
- `formal-report-summary.md`
- `pr-ready-fallback.md`
- `checkpoint.json`

If review gates block a live run, treat the fallback evidence as the product output and do not force PR creation.
