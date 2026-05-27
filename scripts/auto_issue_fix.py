"""Codex plugin adapter for vendored RepoHarness Auto Issue Fix."""

from __future__ import annotations

from pathlib import Path
import sys


class WorkspaceRootRequiredError(ValueError):
    pass


def plugin_root() -> Path:
    return Path(__file__).resolve().parents[1]


def vendor_root(root: Path | None = None) -> Path:
    return (root or plugin_root()) / "vendor" / "repo-harness"


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def _has_option(argv: list[str], option: str) -> bool:
    return any(item == option or item.startswith(option + "=") for item in argv)


def normalize_argv_workspace(argv: list[str], root: Path | None = None, cwd: Path | None = None) -> list[str]:
    args = list(argv)
    if "-h" in args or "--help" in args:
        return args
    if _has_option(args, "--workspace-root"):
        return args
    root = (root or plugin_root()).resolve()
    current = (cwd or Path.cwd()).resolve()
    if current == root or _is_relative_to(current, root):
        raise WorkspaceRootRequiredError(
            "Auto Issue Fix plugin was invoked from inside the plugin repository. "
            "Run it from the target workspace or pass --workspace-root <target-workspace>."
        )
    return [*args, "--workspace-root", str(current)]


def purge_non_vendor_repo_harness_modules(vendor: Path) -> None:
    vendor = vendor.resolve()
    for name, module in list(sys.modules.items()):
        if name != "repo_harness" and not name.startswith("repo_harness."):
            continue
        module_file = getattr(module, "__file__", None)
        if not module_file or not _is_relative_to(Path(module_file), vendor):
            sys.modules.pop(name, None)


def prepend_vendor_repo_harness(root: Path | None = None) -> Path:
    vendor = vendor_root(root)
    package_dir = vendor / "repo_harness"
    if not package_dir.exists():
        raise RuntimeError(f"vendored RepoHarness package not found: {package_dir}")
    vendor_text = str(vendor)
    sys.path = [item for item in sys.path if str(Path(item or ".").resolve()) != str(vendor.resolve())]
    sys.path.insert(0, vendor_text)
    purge_non_vendor_repo_harness_modules(vendor)
    return vendor


def require_vendored_repo_harness(module, vendor: Path) -> None:
    module_file = getattr(module, "__file__", "")
    if not module_file or not _is_relative_to(Path(module_file), vendor):
        raise RuntimeError(f"repo_harness import did not resolve to vendored package: {module_file or '<unknown>'}")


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
        raw_argv = sys.argv[1:] if argv is None else argv
        normalized_argv = normalize_argv_workspace(raw_argv)
        vendor = prepend_vendor_repo_harness()
        import repo_harness
        from repo_harness.auto_issue_fix import run_auto_issue_fix_argv
        from repo_harness.auto_issue_fix.security import redact_text

        require_vendored_repo_harness(repo_harness, vendor)
    except WorkspaceRootRequiredError as exc:
        print(f"auto-issue-fix plugin adapter requires a target workspace: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"auto-issue-fix plugin adapter failed to load vendored RepoHarness: {exc}", file=sys.stderr)
        return 2

    code, output, record = run_auto_issue_fix_argv(normalized_argv)
    ensure_plugin_fallback_evidence(record, redact_text)
    if output:
        stream = sys.stderr if code == 2 else sys.stdout
        print(output, file=stream)
    return int(code)


if __name__ == "__main__":
    raise SystemExit(main())
