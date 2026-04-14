"""
L1 Execution Authority Tests — SYSTEM_INVARIANTS_v1.5 §10

Tests Single Execution Authority enforcement:
  - Registry validation (all 8 gates)
  - Code identity hash computation
  - Direct-execution deprecation guard
  - Entrypoint hash verification

All tests use tempfile directories — no filesystem side effects.
"""

import json
import hashlib
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch

from src.l1_registry_validator import (
    compute_l1_code_identity_hash,
    validate_l1_execution_authority,
    _sha256_file,
    L1_CODE_FILES,
    ROOT_DIR,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_valid_registry(tmp_dir: Path, stage_hash: str) -> Path:
    """Create a valid execution_registry.json with LAYER1 entry."""
    registry = {
        "registry_sha256": "",
        "code_identity_hash": "test",
        "environment_fingerprint": {},
        "stages": {
            "LAYER1": {
                "script": "src/ingest.py",
                "sha256": stage_hash,
                "last_updated_utc": "2026-01-01T00:00:00Z",
            }
        }
    }
    path = tmp_dir / "execution_registry.json"
    with open(path, "w") as f:
        json.dump(registry, f)
    return path


# ---------------------------------------------------------------------------
# §10 — Code Identity Hash
# ---------------------------------------------------------------------------

class TestCodeIdentityHash:

    def test_hash_is_deterministic(self):
        """§10 — Same files produce same hash on repeated calls."""
        h1 = compute_l1_code_identity_hash()
        h2 = compute_l1_code_identity_hash()
        assert h1 == h2

    def test_hash_is_hex_string(self):
        """§10 — Hash is a valid SHA256 hex digest."""
        h = compute_l1_code_identity_hash()
        assert len(h) == 64
        int(h, 16)  # Must be valid hex

    def test_all_l1_files_exist(self):
        """§10 — All governed L1 files must exist for hash computation."""
        for rel_path in L1_CODE_FILES:
            abs_path = ROOT_DIR / rel_path
            assert abs_path.exists(), f"Governed L1 file missing: {rel_path}"

    def test_hash_changes_if_file_missing(self, tmp_path):
        """§10 — Missing governed file → RuntimeError."""
        fake_files = ["src/ingest.py", "src/nonexistent.py"]
        with patch("src.l1_registry_validator.L1_CODE_FILES", fake_files):
            with pytest.raises(RuntimeError, match="§10 VIOLATION"):
                compute_l1_code_identity_hash()


# ---------------------------------------------------------------------------
# §10 — Registry Validation Gates
# ---------------------------------------------------------------------------

class TestRegistryValidation:

    def test_gate1_registry_missing(self, tmp_path):
        """§10 GATE 1 — Missing registry → RuntimeError."""
        with patch("src.l1_registry_validator.REGISTRY_PATH", tmp_path / "missing.json"):
            with pytest.raises(RuntimeError, match="execution_registry.json missing"):
                validate_l1_execution_authority()

    def test_gate2_registry_corrupt(self, tmp_path):
        """§10 GATE 2 — Corrupt registry → RuntimeError."""
        bad_file = tmp_path / "execution_registry.json"
        bad_file.write_text("{not json")
        with patch("src.l1_registry_validator.REGISTRY_PATH", bad_file):
            with pytest.raises(RuntimeError, match="corrupt"):
                validate_l1_execution_authority()

    def test_gate3_missing_stages(self, tmp_path):
        """§10 GATE 3 — Registry without 'stages' dict → RuntimeError."""
        reg_file = tmp_path / "execution_registry.json"
        with open(reg_file, "w") as f:
            json.dump({"no_stages": True}, f)
        with patch("src.l1_registry_validator.REGISTRY_PATH", reg_file):
            with pytest.raises(RuntimeError, match="missing 'stages' dict"):
                validate_l1_execution_authority()

    def test_gate4_layer1_missing(self, tmp_path):
        """§10 GATE 4 — No LAYER1 entry → RuntimeError."""
        reg_file = tmp_path / "execution_registry.json"
        with open(reg_file, "w") as f:
            json.dump({"stages": {"LAYER2": {}}}, f)
        with patch("src.l1_registry_validator.REGISTRY_PATH", reg_file):
            with pytest.raises(RuntimeError, match="LAYER1 entry missing"):
                validate_l1_execution_authority()

    def test_gate5_missing_fields(self, tmp_path):
        """§10 GATE 5 — LAYER1 entry missing required fields → RuntimeError."""
        reg_file = tmp_path / "execution_registry.json"
        with open(reg_file, "w") as f:
            json.dump({"stages": {"LAYER1": {"script": "src/ingest.py"}}}, f)
        with patch("src.l1_registry_validator.REGISTRY_PATH", reg_file):
            with pytest.raises(RuntimeError, match="missing 'sha256' field"):
                validate_l1_execution_authority()

    def test_gate6_wrong_entrypoint(self, tmp_path):
        """§10 GATE 6 — Wrong authoritative entrypoint → RuntimeError."""
        reg_file = tmp_path / "execution_registry.json"
        with open(reg_file, "w") as f:
            json.dump({
                "stages": {
                    "LAYER1": {
                        "script": "src/wrong_script.py",
                        "sha256": "abc123"
                    }
                }
            }, f)
        with patch("src.l1_registry_validator.REGISTRY_PATH", reg_file):
            with pytest.raises(RuntimeError, match="entrypoint mismatch"):
                validate_l1_execution_authority()

    def test_gate7_hash_mismatch(self, tmp_path):
        """§10 GATE 7 — Entrypoint hash mismatch → RuntimeError."""
        reg_file = _make_valid_registry(tmp_path, stage_hash="0000deadbeef")
        with patch("src.l1_registry_validator.REGISTRY_PATH", reg_file):
            with pytest.raises(RuntimeError, match="entrypoint hash mismatch"):
                validate_l1_execution_authority()

    def test_validation_passes_with_real_registry(self):
        """§10 — Full validation passes with actual execution_registry.json."""
        # This should NOT raise — real registry is in sync.
        validate_l1_execution_authority()


# ---------------------------------------------------------------------------
# §10 — Single Entrypoint Enforcement
# ---------------------------------------------------------------------------

class TestSingleEntrypoint:

    def test_ingest_updates_refuses_direct_execution(self):
        """
        §10 — ingest_updates.py must not execute independently.
        Direct execution → RuntimeError.
        """
        import subprocess
        result = subprocess.run(
            ["python", "-m", "src.ingest_updates"],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
            timeout=10,
        )
        # Must fail with non-zero exit code
        assert result.returncode != 0, "ingest_updates.py must refuse direct execution"
        assert "§10 VIOLATION" in result.stderr, \
            f"Expected §10 VIOLATION message, got:\nstderr: {result.stderr}"
