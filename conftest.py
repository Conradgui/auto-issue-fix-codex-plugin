"""Pytest bootstrap for the vendored RepoHarness snapshot."""

from __future__ import annotations

from pathlib import Path
import sys


VENDOR_REPO_HARNESS = Path(__file__).resolve().parent / "vendor" / "repo-harness"
if str(VENDOR_REPO_HARNESS) not in sys.path:
    sys.path.insert(0, str(VENDOR_REPO_HARNESS))
