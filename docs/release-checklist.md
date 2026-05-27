# Release Checklist

Run this checklist before pushing plugin `main`.

## Focused Checks

```powershell
uv sync
python scripts/doctor.py
$smokeWorkspace = Join-Path $env:TEMP "auto-issue-fix-plugin-smoke-workspace"
$smokeEvidence = Join-Path $env:TEMP "auto-issue-fix-plugin-smoke-evidence"
New-Item -ItemType Directory -Force -Path $smokeWorkspace | Out-Null
python scripts/auto_issue_fix.py --repo owner/name --issue 123 --dry-run --evidence-dir $smokeEvidence --workspace-root $smokeWorkspace
python -m pytest tests/test_plugin_adapter.py -q
python -m pytest vendor/repo-harness/tests/test_auto_issue_fix.py -q
python -m pytest vendor/repo-harness/tests/test_provider_config_acceptance.py -q
```

## Plugin Validation

```powershell
uv run --no-project --with pyyaml python <plugin-creator>\scripts\validate_plugin.py .
```

## Static Checks

```powershell
ruff check scripts tests vendor/repo-harness/repo_harness vendor/repo-harness/tests
git diff --check
rg -n "MIMO_API_KEY|C:\\\\Users|Administrator|sk-[A-Za-z0-9]|gho_|github_pat" .codex-plugin README.md docs scripts skills tests conftest.py pyproject.toml -g "!docs/release-checklist.md" -S
```

The plugin-maintained sensitive scan must have zero hits. Vendored RepoHarness tests contain intentional fake token fixtures; do not treat those fixture strings as credential leaks unless they appear outside tests or generated evidence.

## Full Regression

```powershell
python -m pytest
Push-Location vendor/repo-harness
python -m pytest
Pop-Location
```

## Publish Gate

- Git status contains only planned files before commit.
- `.repo-harness.toml`, `.pytest-temp-*`, `.pytest_cache/`, `.venv/`, raw session JSON, provider keys, GitHub tokens, and local absolute path dumps are not committed.
- Focused tests pass.
- Plugin validation passes.
- Full regression passes, or any unrelated known issue is explicitly reviewed and accepted before release.
- Final code review has no P0 or P1 findings.
- README and skill examples match the actual repository URL and live safety semantics.
- `vendor/REPO_HARNESS_SOURCE.txt` records the upstream URL, branch, commit SHA, sync date, and subtree prefix.
- `git ls-remote repo-harness refs/heads/main` matches the recorded upstream commit SHA for a fresh sync release, or the release notes explain why the plugin intentionally pins an older snapshot.
