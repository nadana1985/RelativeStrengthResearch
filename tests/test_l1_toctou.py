"""
L1 Governance TOCTOU Tests — SYSTEM_INVARIANTS_v1.5 §2

Tests time-of-check to time-of-use (TOCTOU) hardening in fetch loop:
    - Governance file modified during fetch loop
    - Governance file injected mid-loop
    - Governance file deleted mid-loop
    - Pointer replaced (inode change) during loop
    - freeze_merkle_root.json changed during loop
"""

import json
import os
import time
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from src.ingest import fetch_klines
from src.l1_governance_permissions import (
    capture_governance_snapshot,
     GovernanceSnapshot,
    _GOVERNANCE_DIRS,
    _GOVERNANCE_CRITICAL_FILES,
)
from src.l1_directory_init import (
    FREEZE_LEDGER_DIR,
    UNIVERSE_LEDGER_DIR,
)

# Helpers from test_l1_governance_permissions.py
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from test_l1_governance_permissions import _setup_governance_tree, _restore_writable


class TestFetchLoopTOCTOU:
    """
    Test suite simulating tampering during the long-running fetch_klines loop.
    Enforces that recheck_governance_snapshot is called PRE-WRITE and aborts.
    """

    @pytest.fixture
    def setup_env(self, tmp_path):
        paths = _setup_governance_tree(tmp_path)
        snapshot = None

        with patch("src.l1_governance_permissions._GOVERNANCE_CRITICAL_FILES",
                    [paths["pointer_freeze"], paths["pointer_universe"],
                     paths["merkle_freeze"], paths["merkle_universe"]]), \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR",
                    paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR",
                    paths["universe_ledger"]):
            snapshot = capture_governance_snapshot()

        yield paths, snapshot

        _restore_writable(paths)


    @patch("src.ingest.requests.get")
    @patch("src.ingest.RAW_DATA_DIR")
    @patch("src.ingest.assert_not_production_write")
    def test_file_modified_mid_loop(self, mock_assert, mock_raw_dir, mock_get, setup_env, tmp_path):
        paths, snapshot = setup_env
        mock_raw_dir.return_value = tmp_path
        
        # Ensure we hit the fetch block
        mock_resp = MagicMock()
        mock_resp.json.return_value = [[1000, "1", "2", "3", "4", "5", 1999, "6", 100, "7", "8", "0"]]
        # Second call returns empty to break loop naturally just in case
        def mock_fetch(*args, **kwargs):
            time.sleep(0.05)
            # Tamper!
            paths["merkle_freeze"].write_text('{"merkle_root": "TAMPERED"}')
            return mock_resp

        mock_get.side_effect = mock_fetch

        with patch("src.ingest.recheck_governance_snapshot") as mock_recheck:
            # We want to actually run the real recheck to test the abort logic
            from src.l1_governance_permissions import recheck_governance_snapshot as real_recheck
            mock_recheck.side_effect = real_recheck

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*changed during execution"):
                fetch_klines("BTCUSDT", "http://fake.api", snapshot)

    @patch("src.ingest.requests.get")
    @patch("src.ingest.RAW_DATA_DIR")
    @patch("src.ingest.assert_not_production_write")
    def test_file_injected_mid_loop(self, mock_assert, mock_raw_dir, mock_get, setup_env, tmp_path):
        paths, snapshot = setup_env
        mock_raw_dir.return_value = tmp_path

        mock_resp = MagicMock()
        mock_resp.json.return_value = [[1000, "1", "2", "3", "4", "5", 1999, "6", 100, "7", "8", "0"]]
        def mock_fetch(*args, **kwargs):
            # Inject!
            (paths["freeze_ledger"] / "99.json").write_text('{"epoch": 99}')
            return mock_resp

        mock_get.side_effect = mock_fetch

        with patch("src.ingest.recheck_governance_snapshot") as mock_recheck, \
             patch("src.l1_governance_permissions.FREEZE_LEDGER_DIR", paths["freeze_ledger"]), \
             patch("src.l1_governance_permissions.UNIVERSE_LEDGER_DIR", paths["universe_ledger"]):
            from src.l1_governance_permissions import recheck_governance_snapshot as real_recheck
            mock_recheck.side_effect = real_recheck

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*appeared during execution"):
                fetch_klines("ETHUSDT", "http://fake.api", snapshot)

    @patch("src.ingest.requests.get")
    @patch("src.ingest.RAW_DATA_DIR")
    @patch("src.ingest.assert_not_production_write")
    def test_file_deleted_mid_loop(self, mock_assert, mock_raw_dir, mock_get, setup_env, tmp_path):
        paths, snapshot = setup_env
        mock_raw_dir.return_value = tmp_path

        mock_resp = MagicMock()
        mock_resp.json.return_value = [[1000, "1", "2", "3", "4", "5", 1999, "6", 100, "7", "8", "0"]]
        def mock_fetch(*args, **kwargs):
            # Delete!
            paths["pointer_universe"].unlink()
            return mock_resp

        mock_get.side_effect = mock_fetch

        with patch("src.ingest.recheck_governance_snapshot") as mock_recheck:
            from src.l1_governance_permissions import recheck_governance_snapshot as real_recheck
            mock_recheck.side_effect = real_recheck

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*deleted during execution"):
                fetch_klines("SOLUSDT", "http://fake.api", snapshot)

    @patch("src.ingest.requests.get")
    @patch("src.ingest.RAW_DATA_DIR")
    @patch("src.ingest.assert_not_production_write")
    def test_pointer_replaced_mid_loop(self, mock_assert, mock_raw_dir, mock_get, setup_env, tmp_path):
        paths, snapshot = setup_env
        mock_raw_dir.return_value = tmp_path

        mock_resp = MagicMock()
        mock_resp.json.return_value = [[1000, "1", "2", "3", "4", "5", 1999, "6", 100, "7", "8", "0"]]
        def mock_fetch(*args, **kwargs):
            # Replace (Inode change + content change)
            pointer = paths["pointer_freeze"]
            original_stat = pointer.stat()
            pointer.unlink()
            pointer.write_text('{"test": "REPLACED"}')
            os.utime(pointer, ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns))
            return mock_resp

        mock_get.side_effect = mock_fetch

        with patch("src.ingest.recheck_governance_snapshot") as mock_recheck:
            from src.l1_governance_permissions import recheck_governance_snapshot as real_recheck
            mock_recheck.side_effect = real_recheck

            with pytest.raises(RuntimeError, match="§2 VIOLATION.*content changed|§2 VIOLATION.*size changed"):
                fetch_klines("DOGEUSDT", "http://fake.api", snapshot)
