from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import types


ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "scripts" / "auto_issue_fix.py"
DOCTOR = ROOT / "scripts" / "doctor.py"


def _load_adapter_module():
    spec = importlib.util.spec_from_file_location("plugin_auto_issue_fix", ADAPTER)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_adapter_prepends_vendored_repo_harness(monkeypatch):
    module = _load_adapter_module()
    monkeypatch.setattr(sys, "path", ["C:/tmp/global-site-packages"])

    vendor = module.prepend_vendor_repo_harness(ROOT)

    assert vendor == ROOT / "vendor" / "repo-harness"
    assert Path(sys.path[0]).resolve() == vendor.resolve()


def test_adapter_imports_vendored_repo_harness_after_preloaded_global(monkeypatch, tmp_path):
    module = _load_adapter_module()
    fake = types.ModuleType("repo_harness")
    fake.__file__ = str(tmp_path / "site-packages" / "repo_harness" / "__init__.py")
    monkeypatch.setitem(sys.modules, "repo_harness", fake)

    vendor = module.prepend_vendor_repo_harness(ROOT)
    import repo_harness

    assert Path(repo_harness.__file__).resolve().is_relative_to(vendor.resolve())


def test_adapter_rejects_plugin_root_without_workspace_root(tmp_path):
    completed = subprocess.run(
        [
            sys.executable,
            str(ADAPTER),
            "--repo",
            "owner/name",
            "--issue",
            "123",
            "--dry-run",
            "--evidence-dir",
            str(tmp_path / "evidence"),
        ],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert completed.returncode == 2
    assert "--workspace-root <target-workspace>" in completed.stderr


def test_adapter_help_works_from_plugin_root():
    completed = subprocess.run(
        [sys.executable, str(ADAPTER), "--help"],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr + completed.stdout
    assert "repo-harness auto-issue-fix" in completed.stdout


def test_adapter_dry_run_writes_standard_evidence(tmp_path):
    evidence_dir = tmp_path / "evidence"
    workspace_root = tmp_path / "workspace"
    workspace_root.mkdir()

    completed = subprocess.run(
        [
            sys.executable,
            str(ADAPTER),
            "--repo",
            "owner/name",
            "--issue",
            "123",
            "--dry-run",
            "--evidence-dir",
            str(evidence_dir),
            "--workspace-root",
            str(workspace_root),
            "--include-local-paths",
        ],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr + completed.stdout
    assert "Auto Issue Fix safe preview complete" in completed.stdout
    for filename in (
        "run-record.md",
        "run-record.json",
        "formal-report-summary.md",
        "pr-ready-fallback.md",
        "checkpoint.json",
    ):
        assert (evidence_dir / filename).exists(), filename
    record = json.loads((evidence_dir / "run-record.json").read_text(encoding="utf-8"))
    assert Path(record["workspace_path"]).resolve() == workspace_root.resolve()


def test_adapter_defaults_workspace_root_to_external_cwd(tmp_path):
    evidence_dir = tmp_path / "evidence"
    workspace_root = tmp_path / "target-workspace"
    workspace_root.mkdir()

    completed = subprocess.run(
        [
            sys.executable,
            str(ADAPTER),
            "--repo",
            "owner/name",
            "--issue",
            "123",
            "--dry-run",
            "--evidence-dir",
            str(evidence_dir),
            "--include-local-paths",
        ],
        cwd=workspace_root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr + completed.stdout
    record = json.loads((evidence_dir / "run-record.json").read_text(encoding="utf-8"))
    assert Path(record["workspace_path"]).resolve() == workspace_root.resolve()


def test_doctor_succeeds_in_plugin_workspace():
    completed = subprocess.run(
        [sys.executable, str(DOCTOR)],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr + completed.stdout
    assert "PASS auto-issue-fix-import" in completed.stdout
    assert "PASS provider-config" in completed.stdout
