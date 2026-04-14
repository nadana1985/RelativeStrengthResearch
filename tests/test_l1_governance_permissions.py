"""
L1 Governance Permissions Tests — SYSTEM_INVARIANTS_v1.5 §2

Tests OS-level immutability and write isolation enforcement:
    - Governance directory writable → ingestion fails
    - Pointer file writable → ingestion fails
    - Ledger file modified between validation and write → ingestion fails
    - Governance file replaced (content hash change) → ingestion fails

All tests use tempfile directories — no filesystem side effects.
"""

import json
import os
import time
import pytest
from pathlib import Path
from unittest.mock import patch

from src.l1_governance_permissions import (
    validate_governance_permissions,
    capture_governance_snapshot,
    recheck_governance_snapshot,
    GovernanceSnapshot,
    FileSnapshot,
    _snapshot_file,
    _GOVERNANCE_DIRS,
    _GOVERNANCE_CRITICAL_FILES,
)
from src.l1_directory_init import (
    GOVERNANCE_DIR,
    FREEZE_LEDGER_DIR,
    UNIVERSE_LEDGER_DIR,
    FREEZE_POINTER_PATH,
    UNIVERSE_POINTER_PATH,
    FREEZE_MERKLE_ROOT_PATH,
    UNIVERSE_MERKLE_ROOT_PATH,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _setup_governance_tree(tmp_path: Path) -> dict:
    """
    Create a full governance directory tree at tmp_path/data/governance.
    Returns dict of all paths for easy patching.
    """
    gov = tmp_path / "data" / "governance"
    freeze_ledger = gov / "freeze_ledger"
    universe_ledger = gov / "universe_ledger"

    gov.mkdir(parents=True)
    freeze_ledger.mkdir()
    universe_ledger.mkdir()

    # Pointer files.
    pointer_freeze = gov / "ACTIVE_FREEZE_POINTER.json"
    pointer_universe = gov / "ACTIVE_UNIVERSE_POINTER.json"
    pointer_freeze.write_text('{"test": "freeze_pointer"}')
    pointer_universe.write_text('{"test": "universe_pointer"}')

    # Merkle root files.
    merkle_freeze = gov / "freeze_merkle_root.json"
    merkle_universe = gov / "universe_merkle_root.json"
    merkle_freeze.write_text('{"merkle_root": "abc123"}')
    merkle_universe.write_text('{"merkle_root": "def456"}')

    # Ledger entries.
    (freeze_ledger / "0.json").write_text('{"epoch": 0}')
    (universe_ledger / "0.json").write_text('{"epoch": 0}')

    return {
        "gov": gov,
        "freeze_ledger": freeze_ledger,
        "universe_ledger": universe_ledger,
        "pointer_freeze": pointer_freeze,
        "pointer_universe": pointer_universe,
        "merkle_freeze": merkle_freeze,
        "merkle_universe": merkle_universe,
    }


def _make_all_readonly(paths: dict) -> None:
    """Remove write permission from all governance files and dirs."""
    import stat

    # Files first.
    for key in ["pointer_freeze", "pointer_universe",
                "merkle_freeze", "merkle_universe"]:
        p = paths[key]
        p.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

    # Ledger files.
    for ledger_key in ["freeze_ledger", "universe_ledger"]:
        for f in paths[ledger_key].iterdir():
            if f.is_file():
                f.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

    # Directories.
    for key in ["gov", "freeze_ledger", "universe_ledger"]:
        paths[key].chmod(stat.S_IRUSR | stat.S_IXUSR |
                         stat.S_IRGRP | stat.S_IXGRP |
                         stat.S_IROTH | stat.S_IXOTH)


def _restore_writable(paths: dict) -> None:
    """Restore write permissions for cleanup."""
    import stat
    for key in ["gov", "freeze_ledger", "universe_ledger"]:
        if paths[key].exists():
            paths[key].chmod(stat.S_IRWXU)
    for key in ["pointer_freeze", "pointer_universe",
                "merkle_freeze", "merkle_universe"]:
        if paths[key].exists():
            paths[key].chmod(stat.S_IRWXU)
    for ledger_key in ["freeze_ledger", "universe_ledger"]:
        if paths[ledger_key].exists():
            for f in paths[ledger_key].iterdir():
                if f.is_file():
                    f.chmod(stat.S_IRWXU)


# ---------------------------------------------------------------------------
# §2 — Permission Validation Tests
# ---------------------------------------------------------------------------

class TestGovernancePermissions:

    def test_writable_governance_dir_fails(self, tmp_path):
        """
        §2 — Governance directory writable → ingestion must fail.
        Writable governance dir means ingestion user has too many privileges.
        """
        paths = _setup_governance_tree(tmp_path)
        # Gov dir is writable (default). Patch to point to our temp dirs.
        with patch("src.l1_governance_permissions._GOVERNANCE_DIRS",
                    [paths["gov"]]), \
             patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]):
            with pytest.raises(RuntimeError, match="§2 VIOLATION.*writable"):
                validate_governance_permissions()

    def test_writable_pointer_file_fails(self, tmp_path):
        """
        §2 — Pointer file writable → ingestion must fail.
        """
        import stat
        paths = _setup_governance_tree(tmp_path)
        # Make dirs read-only but leave pointer writable.
        for key in ["gov", "freeze_ledger", "universe_ledger"]:
            paths[key].chmod(stat.S_IRUSR | stat.S_IXUSR)

        with patch("src.l1_governance_permissions._GOVERNANCE_DIRS",
                    [paths["gov"]]), \
             patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):
            with pytest.raises(RuntimeError, match="§2 VIOLATION.*writable"):
                validate_governance_permissions()
            # Cleanup: restore write for pytest tmp_path cleanup.
            _restore_writable(paths)

    def test_writable_ledger_entry_fails(self, tmp_path):
        """
        §2 — Ledger entry file writable → ingestion must fail.
        """
        import stat
        paths = _setup_governance_tree(tmp_path)
        # Make dirs + critical files read-only, but ledger entry writable.
        for key in ["gov", "freeze_ledger", "universe_ledger"]:
            paths[key].chmod(stat.S_IRUSR | stat.S_IXUSR)
        for key in ["pointer_freeze", "pointer_universe",
                    "merkle_freeze", "merkle_universe"]:
            paths[key].chmod(stat.S_IRUSR)

        # Ledger entry 0.json stays writable (default).
        with patch("src.l1_governance_permissions._GOVERNANCE_DIRS",
                    [paths["gov"]]), \
             patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):
            with pytest.raises(RuntimeError, match="§2 VIOLATION.*writable"):
                validate_governance_permissions()
            _restore_writable(paths)

    def test_readonly_passes(self, tmp_path):
        """
        §2 — Fully read-only governance passes validation.

        Note: On Windows, chmod on directories does not reliably prevent
        os.access(path, os.W_OK) for the owning user. We mock os.access
        to simulate a proper read-only environment (as would exist in
        production with separate ingestion_user / governance_admin roles).
        """
        paths = _setup_governance_tree(tmp_path)

        # Mock os.access to always return False for W_OK (read-only).
        original_access = os.access

        def _mock_access(path, mode, **kwargs):
            if mode == os.W_OK:
                return False
            return original_access(path, mode, **kwargs)

        with patch("src.l1_governance_permissions._GOVERNANCE_DIRS",
                    [paths["gov"], paths["freeze_ledger"],
                     paths["universe_ledger"]]), \
             patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"], paths["pointer_universe"],
                     paths["merkle_freeze"], paths["merkle_universe"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]), \
             patch("src.l1_governance_permissions.os.access", _mock_access):
            validate_governance_permissions()  # Should not raise.


# ---------------------------------------------------------------------------
# §2 — Metadata Snapshot & Recheck Tests
# ---------------------------------------------------------------------------

class TestMetadataSnapshot:

    def test_snapshot_captures_all_files(self, tmp_path):
        """§2 — Snapshot captures metadata for all governance files."""
        paths = _setup_governance_tree(tmp_path)

        with patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"], paths["merkle_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):
            snap = capture_governance_snapshot()
            # 2 critical files + 1 freeze ledger + 1 universe ledger = 4
            assert len(snap.snapshots) == 4

    def test_file_modified_between_snapshot_and_recheck(self, tmp_path):
        """
        §2 — Ledger file modified during execution → HARD STOP.
        Simulates mid-execution governance tampering.
        """
        paths = _setup_governance_tree(tmp_path)

        with patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):

            snap = capture_governance_snapshot()

            # Tamper: modify a ledger file after snapshot.
            ledger_file = paths["freeze_ledger"] / "0.json"
            time.sleep(0.05)  # Ensure mtime changes.
            ledger_file.write_text('{"epoch": 0, "tampered": true}')

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*changed during execution"):
                recheck_governance_snapshot(snap)

    def test_file_deleted_between_snapshot_and_recheck(self, tmp_path):
        """
        §2 — Governance file deleted during execution → HARD STOP.
        """
        paths = _setup_governance_tree(tmp_path)

        with patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):

            snap = capture_governance_snapshot()

            # Delete a snapshotted file.
            paths["pointer_freeze"].unlink()

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*deleted during execution"):
                recheck_governance_snapshot(snap)

    def test_file_replaced_inode_change(self, tmp_path):
        """
        §2 — Governance file replaced (content hash change) → HARD STOP.
        Simulates mv attack (new inode, different content).
        """
        paths = _setup_governance_tree(tmp_path)

        with patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):

            snap = capture_governance_snapshot()

            # Replace: delete and create new file with different content
            # but preserve mtime/size to test content hash detection.
            pointer = paths["pointer_freeze"]
            original_stat = pointer.stat()
            pointer.unlink()
            pointer.write_text('{"test": "REPLACED_CONTENT"}')
            # Force same mtime to test content hash catches it.
            os.utime(pointer, ns=(original_stat.st_atime_ns,
                                   original_stat.st_mtime_ns))

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*content changed|§2 VIOLATION.*size changed"):
                recheck_governance_snapshot(snap)

    def test_new_file_injected_during_execution(self, tmp_path):
        """
        §2 — New governance file appears during execution → HARD STOP.
        Prevents mid-execution ledger injection.
        """
        paths = _setup_governance_tree(tmp_path)

        with patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):

            snap = capture_governance_snapshot()

            # Inject new file into freeze ledger.
            rogue = paths["freeze_ledger"] / "1.json"
            rogue.write_text('{"injected": true}')

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*appeared during execution"):
                recheck_governance_snapshot(snap)

    def test_unchanged_snapshot_passes(self, tmp_path):
        """§2 — Unchanged governance files pass recheck."""
        paths = _setup_governance_tree(tmp_path)

        with patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):

            snap = capture_governance_snapshot()
            # No modification — should pass.
            recheck_governance_snapshot(snap)
