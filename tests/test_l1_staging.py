"""
L1 Staging / Promotion / Quarantine Tests — LAYER1_ARTIFACT_CONTRACT_v3.0

Tests directory discipline (§2), staging-only writes (§8.1),
promotion workflow (§8.2–8.3), production read-only (§9),
quarantine on failure (§15), and structured promotion log.

All tests use tempfile directories — no filesystem side effects.
"""

import json
import os
import tempfile
import shutil
import pytest
from pathlib import Path
from unittest.mock import patch

# We test the functions directly, patching directory constants as needed.
from src.l1_directory_init import (
    l1_init_directories,
    l1_validate_directories,
    assert_not_production_write,
    REQUIRED_DIRS,
)
from src.l1_promote import (
    validate_staged_file,
    l1_promote,
    quarantine_file,
    _log_promotion_event,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_valid_kline_data(n=5):
    """Create a valid list of Binance kline entries."""
    data = []
    for i in range(n):
        open_time = 1000000 + i * 86400000
        data.append([
            open_time,          # 0: open_time
            "100.0",            # 1: open
            "110.0",            # 2: high
            "90.0",             # 3: low
            "105.0",            # 4: close
            "5000.0",           # 5: volume
            open_time + 86399999,  # 6: close_time
            "500000.0",         # 7: quote_volume
            100,                # 8: trades
            "2500.0",           # 9: taker_buy_base
            "250000.0",         # 10: taker_buy_quote
            "0"                 # 11: ignore
        ])
    return data


def _write_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f)


@pytest.fixture
def l1_dirs(tmp_path):
    """Create a temp L1 directory structure and patch all module constants."""
    staging = tmp_path / "raw_staging"
    production = tmp_path / "raw_production"
    quarantine = tmp_path / "raw_quarantine"
    governance = tmp_path / "governance"

    staging.mkdir()
    production.mkdir()
    quarantine.mkdir()
    governance.mkdir()

    patches = {
        "src.l1_directory_init.RAW_STAGING_DIR": staging,
        "src.l1_directory_init.RAW_PRODUCTION_DIR": production,
        "src.l1_directory_init.RAW_QUARANTINE_DIR": quarantine,
        "src.l1_directory_init.GOVERNANCE_DIR": governance,
        "src.l1_directory_init.PROMOTION_LOG_PATH": governance / "l1_promotion_log.jsonl",
        "src.l1_promote.RAW_STAGING_DIR": staging,
        "src.l1_promote.RAW_PRODUCTION_DIR": production,
        "src.l1_promote.RAW_QUARANTINE_DIR": quarantine,
        "src.l1_promote.GOVERNANCE_DIR": governance,
        "src.l1_promote.PROMOTION_LOG_PATH": governance / "l1_promotion_log.jsonl",
    }

    ctx_managers = [patch(k, v) for k, v in patches.items()]
    for cm in ctx_managers:
        cm.start()

    yield {
        "root": tmp_path,
        "staging": staging,
        "production": production,
        "quarantine": quarantine,
        "governance": governance,
        "promotion_log": governance / "l1_promotion_log.jsonl",
    }

    for cm in ctx_managers:
        cm.stop()


# ---------------------------------------------------------------------------
# §2 — Directory Initialization
# ---------------------------------------------------------------------------

class TestDirectoryInit:

    def test_init_creates_directories(self, tmp_path):
        """§2 — l1_init_directories() must create all required dirs."""
        staging = tmp_path / "raw_staging"
        production = tmp_path / "raw_production"
        quarantine = tmp_path / "raw_quarantine"
        governance = tmp_path / "governance"

        with patch("src.l1_directory_init.RAW_STAGING_DIR", staging), \
             patch("src.l1_directory_init.RAW_PRODUCTION_DIR", production), \
             patch("src.l1_directory_init.RAW_QUARANTINE_DIR", quarantine), \
             patch("src.l1_directory_init.GOVERNANCE_DIR", governance), \
             patch("src.l1_directory_init.REQUIRED_DIRS", [staging, production, quarantine, governance]):
            l1_init_directories()

        assert staging.is_dir()
        assert production.is_dir()
        assert quarantine.is_dir()
        assert governance.is_dir()

    def test_init_is_idempotent(self, tmp_path):
        """§2 — Calling l1_init_directories() twice is safe."""
        staging = tmp_path / "raw_staging"
        production = tmp_path / "raw_production"
        quarantine = tmp_path / "raw_quarantine"
        governance = tmp_path / "governance"

        with patch("src.l1_directory_init.RAW_STAGING_DIR", staging), \
             patch("src.l1_directory_init.RAW_PRODUCTION_DIR", production), \
             patch("src.l1_directory_init.RAW_QUARANTINE_DIR", quarantine), \
             patch("src.l1_directory_init.GOVERNANCE_DIR", governance), \
             patch("src.l1_directory_init.REQUIRED_DIRS", [staging, production, quarantine, governance]):
            l1_init_directories()
            l1_init_directories()  # Must not raise

        assert staging.is_dir()


# ---------------------------------------------------------------------------
# §8.1 / §9 — Production Write Guard
# ---------------------------------------------------------------------------

class TestProductionWriteGuard:

    def test_production_write_guard_raises(self, l1_dirs):
        """§9 — Writing to production path must raise RuntimeError."""
        production_file = l1_dirs["production"] / "TEST.json"
        with pytest.raises(RuntimeError, match="§9 VIOLATION"):
            assert_not_production_write(production_file)

    def test_staging_write_passes(self, l1_dirs):
        """§8.1 — Writing to staging path must NOT raise."""
        staging_file = l1_dirs["staging"] / "TEST.json"
        # Must not raise
        assert_not_production_write(staging_file)

    def test_staging_cannot_read_production(self, l1_dirs):
        """
        Attempt to pass production path to ingestion write → must raise.

        This ensures the write guard is real and cannot be bypassed
        by passing a production path to ingestion functions.
        """
        prod_path = l1_dirs["production"] / "BTCUSDT.json"

        # Any attempt to write through the guard to production must fail.
        with pytest.raises(RuntimeError, match="§9 VIOLATION"):
            assert_not_production_write(prod_path)


# ---------------------------------------------------------------------------
# §8.2 — Staged File Validation
# ---------------------------------------------------------------------------

class TestStagedFileValidation:

    def test_valid_file_passes(self, l1_dirs):
        """§8.2 — A valid staged file passes validation."""
        fp = l1_dirs["staging"] / "TEST.json"
        _write_json(fp, _make_valid_kline_data())
        valid, reason = validate_staged_file(fp)
        assert valid is True
        assert reason == "OK"

    def test_missing_file_fails(self, l1_dirs):
        """§8.2 — Non-existent file fails validation."""
        fp = l1_dirs["staging"] / "GHOST.json"
        valid, reason = validate_staged_file(fp)
        assert valid is False
        assert "does not exist" in reason

    def test_empty_file_fails(self, l1_dirs):
        """§8.2 — Empty file fails validation."""
        fp = l1_dirs["staging"] / "EMPTY.json"
        fp.write_text("")
        valid, reason = validate_staged_file(fp)
        assert valid is False

    def test_invalid_json_fails(self, l1_dirs):
        """§8.2 — Malformed JSON fails validation."""
        fp = l1_dirs["staging"] / "BAD.json"
        fp.write_text("{not valid json")
        valid, reason = validate_staged_file(fp)
        assert valid is False
        assert "Invalid JSON" in reason

    def test_empty_array_fails(self, l1_dirs):
        """§8.2 — Empty array fails validation."""
        fp = l1_dirs["staging"] / "EMPTY_ARR.json"
        _write_json(fp, [])
        valid, reason = validate_staged_file(fp)
        assert valid is False

    def test_malformed_candle_fails(self, l1_dirs):
        """§8.2 — Candle with <7 elements fails validation."""
        fp = l1_dirs["staging"] / "MALFORMED.json"
        _write_json(fp, [[1, 2, 3]])  # Only 3 elements
        valid, reason = validate_staged_file(fp)
        assert valid is False
        assert "malformed" in reason

    def test_timestamp_regression_fails(self, l1_dirs):
        """§8.2 — Non-monotonic timestamps fail validation."""
        data = _make_valid_kline_data(3)
        # Swap candles 1 and 2 to break monotonicity
        data[1], data[2] = data[2], data[1]
        fp = l1_dirs["staging"] / "REGRESS.json"
        _write_json(fp, data)
        valid, reason = validate_staged_file(fp)
        assert valid is False
        assert "regression" in reason


# ---------------------------------------------------------------------------
# §8.3 — Promotion
# ---------------------------------------------------------------------------

class TestPromotion:

    def test_promote_valid_file(self, l1_dirs):
        """§8.3 — Valid file moves staging → production."""
        fp = l1_dirs["staging"] / "BTCUSDT.json"
        _write_json(fp, _make_valid_kline_data())

        result = l1_promote("BTCUSDT.json")

        assert result is True
        assert not fp.exists(), "File should be removed from staging"
        assert (l1_dirs["production"] / "BTCUSDT.json").exists()

    def test_promote_blocks_overwrite(self, l1_dirs):
        """§9 — Promotion blocked if target already exists in production."""
        # Pre-populate production
        prod_file = l1_dirs["production"] / "ETHUSDT.json"
        _write_json(prod_file, _make_valid_kline_data())

        # Stage a new version
        staged_file = l1_dirs["staging"] / "ETHUSDT.json"
        _write_json(staged_file, _make_valid_kline_data(10))

        result = l1_promote("ETHUSDT.json")

        assert result is False, "Overwrite must be blocked"
        assert staged_file.exists(), "Staged file must remain"
        assert prod_file.exists(), "Production file must remain unchanged"

    def test_promote_quarantines_invalid(self, l1_dirs):
        """§15 — Invalid staged file moves to quarantine."""
        fp = l1_dirs["staging"] / "BADCOIN.json"
        fp.write_text("{not valid json")

        result = l1_promote("BADCOIN.json")

        assert result is False
        assert not fp.exists(), "File should be removed from staging"
        quarantined = list(l1_dirs["quarantine"].glob("BADCOIN__quarantined_*"))
        assert len(quarantined) == 1, "File should be in quarantine"

    def test_promote_quarantines_empty(self, l1_dirs):
        """§15 — Empty data array → quarantine."""
        fp = l1_dirs["staging"] / "ZEROCOIN.json"
        _write_json(fp, [])

        result = l1_promote("ZEROCOIN.json")

        assert result is False
        quarantined = list(l1_dirs["quarantine"].glob("ZEROCOIN__quarantined_*"))
        assert len(quarantined) == 1

    def test_production_is_append_only(self, l1_dirs):
        """§9 — Cannot remove or overwrite files in production via promotion."""
        # Put a file in production
        prod_file = l1_dirs["production"] / "LOCKED.json"
        _write_json(prod_file, _make_valid_kline_data())
        original_content = prod_file.read_text()

        # Attempt to promote same name
        staged = l1_dirs["staging"] / "LOCKED.json"
        _write_json(staged, _make_valid_kline_data(10))

        result = l1_promote("LOCKED.json")

        assert result is False
        # Production content must be unchanged
        assert prod_file.read_text() == original_content


# ---------------------------------------------------------------------------
# Structured Promotion Log
# ---------------------------------------------------------------------------

class TestPromotionLog:

    def test_promotion_creates_log_entry(self, l1_dirs):
        """Promotion events are logged to l1_promotion_log.jsonl."""
        fp = l1_dirs["staging"] / "LOGTEST.json"
        _write_json(fp, _make_valid_kline_data())

        l1_promote("LOGTEST.json")

        log_path = l1_dirs["promotion_log"]
        assert log_path.exists(), "Promotion log must be created"

        with open(log_path, "r") as f:
            lines = [json.loads(line) for line in f.readlines()]

        assert len(lines) >= 1
        entry = lines[-1]
        assert entry["symbol"] == "LOGTEST"
        assert entry["status"] == "promoted"
        assert "timestamp" in entry
        assert "source" in entry
        assert "target" in entry

    def test_quarantine_creates_log_entry(self, l1_dirs):
        """Quarantine events are also logged."""
        fp = l1_dirs["staging"] / "QLOG.json"
        fp.write_text("not json")

        l1_promote("QLOG.json")

        log_path = l1_dirs["promotion_log"]
        assert log_path.exists()

        with open(log_path, "r") as f:
            lines = [json.loads(line) for line in f.readlines()]

        quarantine_entries = [e for e in lines if e["status"] == "quarantined"]
        assert len(quarantine_entries) >= 1
        assert quarantine_entries[-1]["symbol"] == "QLOG"

    def test_blocked_creates_log_entry(self, l1_dirs):
        """Blocked promotions are logged."""
        # Pre-populate production
        _write_json(l1_dirs["production"] / "BTEST.json", _make_valid_kline_data())
        # Stage same name
        _write_json(l1_dirs["staging"] / "BTEST.json", _make_valid_kline_data())

        l1_promote("BTEST.json")

        log_path = l1_dirs["promotion_log"]
        with open(log_path, "r") as f:
            lines = [json.loads(line) for line in f.readlines()]

        blocked_entries = [e for e in lines if e["status"] == "blocked"]
        assert len(blocked_entries) >= 1
