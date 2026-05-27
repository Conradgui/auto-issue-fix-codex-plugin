from __future__ import annotations

import importlib.util
from pathlib import Path
import subprocess
import sys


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


def test_adapter_dry_run_writes_standard_evidence(tmp_path):
    evidence_dir = tmp_path / "evidence"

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
