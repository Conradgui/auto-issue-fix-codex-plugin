# Changelog

All notable changes to the Auto Issue Fix Codex Plugin are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-06-10

### Changed

- Synced vendored `repo-harness` from commit `0fd936d` (2026-05-27) to `acfca8a` (2026-06-01).
- Vendored runtime now includes:
  - v5 dynamic context budget (up to 400K chars, auto-calculated per model).
  - v4 shell sandbox security fix (metachar bypass prevention).
  - Claude Code Skill compatibility layer (`claude_code_skills.py`).
  - Rich-based enhanced REPL (replaces removed Textual TUI).
  - CJK-aware token estimation (~1.5 tokens/Chinese character).
  - Provider Registry enhancements (`context_window`, `supports_native_tools` fields).
  - SessionStore extracted as independent module.
  - Dead code cleanup and CI enhancements (Python 3.10-3.13 matrix).

### Added

- `LICENSE` file at plugin root (MIT).
- `CHANGELOG.md` (this file).

### Fixed

- Plugin structure now follows `CODEX_PLUGIN_SPEC.md` conventions.

## [0.1.0] - 2026-05-27

### Added

- Initial plugin release.
- Codex plugin manifest (`.codex-plugin/plugin.json`).
- Auto Issue Fix skill (`skills/auto-issue-fix/SKILL.md`).
- Plugin adapter (`scripts/auto_issue_fix.py`).
- Environment diagnostics (`scripts/doctor.py`).
- Vendored RepoHarness snapshot (commit `0fd936d`).
- Plugin adapter tests (7 tests).
- Release checklist and syncing documentation.
