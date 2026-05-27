"""Codex plugin adapter for vendored RepoHarness Auto Issue Fix."""

from __future__ import annotations

from pathlib import Path
import sys


def plugin_root() -> Path:
    return Path(__file__).resolve().parents[1]


def vendor_root(root: Path | None = None) -> Path:
    return (root or plugin_root()) / "vendor" / "repo-harness"


def prepend_vendor_repo_harness(root: Path | None = None) -> Path:
    vendor = vendor_root(root)
    package_dir = vendor / "repo_harness"
    if not package_dir.exists():
        raise RuntimeError(f"vendored RepoHarness package not found: {package_dir}")
    vendor_text = str(vendor)
    sys.path = [item for item in sys.path if str(Path(item or ".").resolve()) != str(vendor.resolve())]
    sys.path.insert(0, vendor_text)
    return vendor


def ensure_plugin_fallback_evidence(record, redact_text) -> None:
    if record is None or getattr(record, "status", "") == "completed":
        return
    evidence_value = str(getattr(record, "evidence_dir", "") or "")
    if not evidence_value:
        return
    evidence_dir = Path(evidence_value)
    fallback_path = evidence_dir / "pr-ready-fallback.md"
    if fallback_path.exists():
        return
    evidence_dir.mkdir(parents=True, exist_ok=True)
    status = redact_text(str(getattr(record, "status", "") or "unknown"))
    summary = redact_text(str(getattr(record, "summary", "") or "No summary recorded."))
    reason = redact_text(str(getattr(record, "fallback_reason", "") or "This run did not create a pull request."))
    fallback_path.write_text(
        "\n".join(
            [
                "# PR-ready fallback",
                "",
                "No pull request was created by this Auto Issue Fix plugin run.",
                "",
                f"- Status: {status}",
                f"- Summary: {summary}",
                f"- Reason: {reason}",
                "",
            ]
        ),
        encoding="utf-8",
    )


def main(argv: list[str] | None = None) -> int:
    try:
        prepend_vendor_repo_harness()
        from repo_harness.auto_issue_fix import run_auto_issue_fix_argv
        from repo_harness.auto_issue_fix.security import redact_text
    except Exception as exc:
        print(f"auto-issue-fix plugin adapter failed to load vendored RepoHarness: {exc}", file=sys.stderr)
        return 2

    code, output, record = run_auto_issue_fix_argv(sys.argv[1:] if argv is None else argv)
    ensure_plugin_fallback_evidence(record, redact_text)
    if output:
        stream = sys.stderr if code == 2 else sys.stdout
        print(output, file=stream)
    return int(code)


if __name__ == "__main__":
    raise SystemExit(main())
