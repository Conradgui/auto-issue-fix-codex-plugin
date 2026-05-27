"""Environment checks for the Auto Issue Fix Codex plugin."""

from __future__ import annotations

from argparse import Namespace
from pathlib import Path
import shutil
import sys

from auto_issue_fix import prepend_vendor_repo_harness, vendor_root


def _check(name: str, ok: bool, detail: str) -> bool:
    status = "PASS" if ok else "FAIL"
    print(f"{status} {name}: {detail}")
    return ok


def main() -> int:
    ok = True
    ok &= _check(
        "python",
        sys.version_info >= (3, 10),
        f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
    )

    vendor = vendor_root()
    ok &= _check("vendor-root", vendor.exists(), str(vendor))
    ok &= _check("vendor-package", (vendor / "repo_harness").exists(), str(vendor / "repo_harness"))

    try:
        prepend_vendor_repo_harness()
        from repo_harness.auto_issue_fix import run_auto_issue_fix_argv
        from repo_harness.config import resolve_runtime_config
        from repo_harness.workspace import WorkspaceContext

        ok &= _check("auto-issue-fix-import", callable(run_auto_issue_fix_argv), "repo_harness.auto_issue_fix")
        args = Namespace(
            cwd=str(Path.cwd()),
            provider="openai",
            _provider_explicit=False,
            model=None,
            _model_explicit=False,
            base_url=None,
            _base_url_explicit=False,
            host=None,
            config=None,
            temperature=0.2,
            top_p=0.9,
            ollama_timeout=300,
            openai_timeout=300,
            max_steps=None,
            _max_steps_explicit=False,
            max_new_tokens=None,
            _max_new_tokens_explicit=False,
            sandbox=None,
            sandbox_backend=None,
        )
        runtime_config = resolve_runtime_config(args, WorkspaceContext.build(Path.cwd()))
        ok &= _check("provider-config", bool(runtime_config.provider), runtime_config.provider)
    except Exception as exc:
        ok &= _check("vendored-import", False, str(exc))

    git_path = shutil.which("git")
    gh_path = shutil.which("gh")
    ok &= _check("git", bool(git_path), git_path or "not found")
    ok &= _check("gh", bool(gh_path), gh_path or "not found")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
