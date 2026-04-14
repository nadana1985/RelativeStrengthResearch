"""
L1 Pointer + Merkle Tamper Tests — LAYER1_ARTIFACT_CONTRACT_v3.0 §3–§6

REQUIRED TAMPER SCENARIOS:
    1. Tampered pointer_self_hash → RuntimeError, no staging write
    2. Tampered ledger_entry_hash → RuntimeError
    3. Missing ledger file → RuntimeError
    4. Broken previous_entry_hash link → RuntimeError
    5. Tampered freeze_merkle_root.json → RuntimeError
    6. Rogue ledger file → RuntimeError

All tests use tempfile directories — no filesystem side effects.
"""

import json
import hashlib
import pytest
import shutil
from pathlib import Path
from unittest.mock import patch

from src.l1_governance_hash import canonical_sha256
from src.l1_pointer_validator import (
    validate_freeze_pointer,
    validate_universe_pointer,
    _validate_pointer,
)
from src.l1_ledger_chain import (
    validate_freeze_ledger_chain,
    _validate_ledger_chain,
)
from src.l1_merkle import (
    compute_merkle_root,
    validate_merkle_root,
)


# ---------------------------------------------------------------------------
# Test Fixtures — Build valid governance structures in temp dirs
# ---------------------------------------------------------------------------

def _make_ledger_entry(epoch_id: str, timestamp: str, freeze_timestamp: str,
                        previous_entry_hash: str | None,
                        merkle_root_snapshot: str) -> dict:
    """Build a valid ledger entry with correct entry_hash."""
    hash_input = {
        "epoch_id": epoch_id,
        "timestamp": timestamp,
        "freeze_timestamp": freeze_timestamp,
        "previous_entry_hash": previous_entry_hash,
        "merkle_root_snapshot": merkle_root_snapshot,
    }
    entry_hash = canonical_sha256(hash_input)
    return {
        **hash_input,
        "entry_hash": entry_hash,
    }


def _make_ledger_chain(ledger_dir: Path, count: int = 3) -> list[dict]:
    """Build a valid chain of ledger entries in a directory. Returns entries."""
    ledger_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    previous_hash = None

    for i in range(count):
        entry = _make_ledger_entry(
            epoch_id=str(i),
            timestamp=f"2026-01-{i+1:02d}T00:00:00Z",
            freeze_timestamp=f"2026-01-{i+1:02d}T12:00:00Z",
            previous_entry_hash=previous_hash,
            merkle_root_snapshot="snapshot_placeholder",
        )
        filepath = ledger_dir / f"{i}.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(entry, f, indent=2)
        previous_hash = entry["entry_hash"]
        entries.append(entry)

    return entries


def _compute_and_store_merkle(entries: list[dict], merkle_path: Path) -> str:
    """Compute Merkle root from entries and write to file. Returns root."""
    entry_hashes = [e["entry_hash"] for e in entries]
    root = compute_merkle_root(entry_hashes)
    with open(merkle_path, "w", encoding="utf-8") as f:
        json.dump({"merkle_root": root}, f)
    return root


def _make_pointer(pointer_path: Path, active_epoch_id: str,
                   ledger_entry_hash: str, expected_merkle_root: str) -> dict:
    """Build and write a valid pointer file. Returns pointer dict."""
    hash_input = {
        "active_epoch_id": active_epoch_id,
        "ledger_entry_hash": ledger_entry_hash,
        "expected_merkle_root": expected_merkle_root,
    }
    pointer = {
        **hash_input,
        "pointer_self_hash": canonical_sha256(hash_input),
    }
    with open(pointer_path, "w", encoding="utf-8") as f:
        json.dump(pointer, f, indent=2)
    return pointer


def _build_full_governance(tmp_path: Path) -> dict:
    """
    Build complete valid freeze governance structure.
    Returns dict with all paths and data for patching.
    """
    gov = tmp_path / "governance"
    gov.mkdir()
    ledger_dir = gov / "freeze_ledger"
    merkle_path = gov / "freeze_merkle_root.json"
    pointer_path = gov / "ACTIVE_FREEZE_POINTER.json"

    entries = _make_ledger_chain(ledger_dir, count=3)
    root = _compute_and_store_merkle(entries, merkle_path)
    last_entry = entries[-1]
    pointer = _make_pointer(
        pointer_path,
        active_epoch_id=last_entry["epoch_id"],
        ledger_entry_hash=last_entry["entry_hash"],
        expected_merkle_root=root,
    )

    return {
        "gov_dir": gov,
        "ledger_dir": ledger_dir,
        "merkle_path": merkle_path,
        "pointer_path": pointer_path,
        "entries": entries,
        "root": root,
        "pointer": pointer,
    }


# ---------------------------------------------------------------------------
# §3 — Pointer Validation Tests
# ---------------------------------------------------------------------------

class TestPointerValidation:

    def test_missing_pointer_file(self, tmp_path):
        """§3 — Missing pointer file → HARD STOP. No auto-bootstrap."""
        missing = tmp_path / "MISSING_POINTER.json"
        with pytest.raises(RuntimeError, match="pointer file missing"):
            _validate_pointer(missing, "TEST")

    def test_corrupt_pointer_json(self, tmp_path):
        """§3 — Corrupt JSON → HARD STOP."""
        bad = tmp_path / "bad.json"
        bad.write_text("{not json")
        with pytest.raises(RuntimeError, match="corrupt"):
            _validate_pointer(bad, "TEST")

    def test_extra_keys_rejected(self, tmp_path):
        """§3 — Extra keys in pointer → HARD STOP. Prevents metadata injection."""
        pointer_path = tmp_path / "pointer.json"
        hash_input = {
            "active_epoch_id": "0",
            "ledger_entry_hash": "abc",
            "expected_merkle_root": "def",
        }
        pointer = {
            **hash_input,
            "pointer_self_hash": canonical_sha256(hash_input),
            "rogue_key": "injected_metadata",  # UNAUTHORIZED
        }
        with open(pointer_path, "w") as f:
            json.dump(pointer, f)
        with pytest.raises(RuntimeError, match="unauthorized keys"):
            _validate_pointer(pointer_path, "TEST")

    def test_missing_keys_rejected(self, tmp_path):
        """§3 — Missing required key → HARD STOP."""
        pointer_path = tmp_path / "pointer.json"
        pointer = {
            "active_epoch_id": "0",
            # missing ledger_entry_hash, expected_merkle_root, pointer_self_hash
        }
        with open(pointer_path, "w") as f:
            json.dump(pointer, f)
        with pytest.raises(RuntimeError, match="missing required keys"):
            _validate_pointer(pointer_path, "TEST")

    def test_tampered_pointer_self_hash(self, tmp_path):
        """
        TAMPER SCENARIO 1:
        §3 — Tampered pointer_self_hash → HARD STOP.
        """
        g = _build_full_governance(tmp_path)
        # Tamper the self-hash.
        with open(g["pointer_path"], "r") as f:
            pointer = json.load(f)
        pointer["pointer_self_hash"] = "0000" + pointer["pointer_self_hash"][4:]
        with open(g["pointer_path"], "w") as f:
            json.dump(pointer, f)

        with pytest.raises(RuntimeError, match="pointer_self_hash mismatch"):
            _validate_pointer(g["pointer_path"], "FREEZE")

    def test_valid_pointer_passes(self, tmp_path):
        """§3 — Valid pointer passes all gates."""
        g = _build_full_governance(tmp_path)
        result = _validate_pointer(g["pointer_path"], "FREEZE")
        assert result["active_epoch_id"] == "2"


# ---------------------------------------------------------------------------
# §4 — Ledger Chain Validation Tests
# ---------------------------------------------------------------------------

class TestLedgerChainValidation:

    def test_tampered_entry_hash(self, tmp_path):
        """
        TAMPER SCENARIO 2:
        §4 — Tampered entry_hash → HARD STOP.
        """
        g = _build_full_governance(tmp_path)
        # Tamper entry_hash in second entry.
        entry_path = g["ledger_dir"] / "1.json"
        with open(entry_path, "r") as f:
            entry = json.load(f)
        entry["entry_hash"] = "0000deadbeef" + entry["entry_hash"][12:]
        with open(entry_path, "w") as f:
            json.dump(entry, f)

        with pytest.raises(RuntimeError, match="entry_hash mismatch"):
            _validate_ledger_chain(g["ledger_dir"], "FREEZE")

    def test_missing_ledger_file(self, tmp_path):
        """
        TAMPER SCENARIO 3:
        §4 — Missing ledger file (gap in chain) → HARD STOP.
        """
        g = _build_full_governance(tmp_path)
        # Delete middle entry (creates gap: 0, 2).
        (g["ledger_dir"] / "1.json").unlink()

        with pytest.raises(RuntimeError, match="non-contiguous epoch IDs"):
            _validate_ledger_chain(g["ledger_dir"], "FREEZE")

    def test_broken_previous_entry_hash_link(self, tmp_path):
        """
        TAMPER SCENARIO 4:
        §4 — Broken previous_entry_hash link → HARD STOP.
        """
        g = _build_full_governance(tmp_path)
        # Rewrite entry 1 with wrong previous_entry_hash.
        entry_path = g["ledger_dir"] / "1.json"
        bad_entry = _make_ledger_entry(
            epoch_id="1",
            timestamp="2026-01-02T00:00:00Z",
            freeze_timestamp="2026-01-02T12:00:00Z",
            previous_entry_hash="wrong_hash_not_linked",  # BROKEN
            merkle_root_snapshot="snapshot_placeholder",
        )
        with open(entry_path, "w") as f:
            json.dump(bad_entry, f)

        with pytest.raises(RuntimeError, match="chain broken"):
            _validate_ledger_chain(g["ledger_dir"], "FREEZE")

    def test_rogue_ledger_file(self, tmp_path):
        """
        TAMPER SCENARIO 6:
        §4 — Rogue file in ledger directory → HARD STOP.
        """
        g = _build_full_governance(tmp_path)
        # Add a rogue file that doesn't match {epoch_id}.json pattern.
        rogue = g["ledger_dir"] / "rogue_payload.json"
        rogue.write_text('{"injected": true}')

        with pytest.raises(RuntimeError, match="rogue file"):
            _validate_ledger_chain(g["ledger_dir"], "FREEZE")

    def test_duplicate_epoch_id_filename(self, tmp_path):
        """§4 — Duplicate epoch filenames are impossible (filesystem),
        but epoch_id inside file mismatching filename → HARD STOP."""
        g = _build_full_governance(tmp_path)
        entry_path = g["ledger_dir"] / "0.json"
        with open(entry_path, "r") as f:
            entry = json.load(f)
        entry["epoch_id"] = "999"  # Mismatch with filename "0.json"
        with open(entry_path, "w") as f:
            json.dump(entry, f)

        with pytest.raises(RuntimeError, match="epoch_id mismatch|entry_hash mismatch"):
            _validate_ledger_chain(g["ledger_dir"], "FREEZE")

    def test_empty_ledger(self, tmp_path):
        """§4 — Empty ledger directory → HARD STOP."""
        ledger_dir = tmp_path / "empty_ledger"
        ledger_dir.mkdir()
        with pytest.raises(RuntimeError, match="ledger is empty"):
            _validate_ledger_chain(ledger_dir, "FREEZE")

    def test_first_entry_nonnull_previous(self, tmp_path):
        """§4 — First entry with non-null previous_entry_hash → HARD STOP."""
        ledger_dir = tmp_path / "ledger"
        ledger_dir.mkdir()
        bad_entry = _make_ledger_entry(
            epoch_id="0",
            timestamp="2026-01-01T00:00:00Z",
            freeze_timestamp="2026-01-01T12:00:00Z",
            previous_entry_hash="should_be_null",  # VIOLATION
            merkle_root_snapshot="snapshot",
        )
        with open(ledger_dir / "0.json", "w") as f:
            json.dump(bad_entry, f)

        with pytest.raises(RuntimeError, match="previous_entry_hash = null"):
            _validate_ledger_chain(ledger_dir, "FREEZE")

    def test_extra_keys_in_entry_rejected(self, tmp_path):
        """§4 — Extra keys in ledger entry → HARD STOP. Prevents field injection."""
        g = _build_full_governance(tmp_path)
        entry_path = g["ledger_dir"] / "0.json"
        with open(entry_path, "r") as f:
            entry = json.load(f)
        entry["injected_field"] = "rogue_metadata"
        with open(entry_path, "w") as f:
            json.dump(entry, f)

        with pytest.raises(RuntimeError, match="unauthorized keys"):
            _validate_ledger_chain(g["ledger_dir"], "FREEZE")

    def test_valid_chain_passes(self, tmp_path):
        """§4 — Valid 3-entry chain passes all gates."""
        g = _build_full_governance(tmp_path)
        result = _validate_ledger_chain(g["ledger_dir"], "FREEZE")
        assert len(result) == 3
        assert result[0]["previous_entry_hash"] is None
        assert result[1]["previous_entry_hash"] == result[0]["entry_hash"]
        assert result[2]["previous_entry_hash"] == result[1]["entry_hash"]


# ---------------------------------------------------------------------------
# §5 — Merkle Root Computation Tests
# ---------------------------------------------------------------------------

class TestMerkleRoot:

    def test_single_entry(self):
        """§5 — Single entry: root == entry_hash."""
        root = compute_merkle_root(["abc123"])
        assert root == "abc123"

    def test_two_entries(self):
        """§5 — Two entries: SHA256(left + right)."""
        left = "aaaa"
        right = "bbbb"
        expected = hashlib.sha256((left + right).encode("utf-8")).hexdigest()
        root = compute_merkle_root([left, right])
        assert root == expected

    def test_three_entries_duplicates_last(self):
        """§5 — Odd count: last node duplicated before pairing."""
        hashes = ["aaaa", "bbbb", "cccc"]
        # Level 1: pair (aaaa,bbbb), pair (cccc,cccc)
        l1_left = hashlib.sha256(("aaaa" + "bbbb").encode("utf-8")).hexdigest()
        l1_right = hashlib.sha256(("cccc" + "cccc").encode("utf-8")).hexdigest()
        expected = hashlib.sha256((l1_left + l1_right).encode("utf-8")).hexdigest()
        root = compute_merkle_root(hashes)
        assert root == expected

    def test_deterministic(self):
        """§5 — Same inputs always produce same root."""
        hashes = ["aaa", "bbb", "ccc", "ddd"]
        r1 = compute_merkle_root(hashes)
        r2 = compute_merkle_root(hashes)
        assert r1 == r2

    def test_empty_raises(self):
        """§5 — Empty hash list → HARD STOP."""
        with pytest.raises(RuntimeError, match="empty hash list"):
            compute_merkle_root([])


# ---------------------------------------------------------------------------
# §6 — Merkle Root Validation Tests
# ---------------------------------------------------------------------------

class TestMerkleRootValidation:

    def test_tampered_merkle_root_file(self, tmp_path):
        """
        TAMPER SCENARIO 5:
        §6 — Tampered freeze_merkle_root.json → HARD STOP.
        """
        g = _build_full_governance(tmp_path)
        # Tamper the stored Merkle root.
        with open(g["merkle_path"], "w") as f:
            json.dump({"merkle_root": "tampered_root_value"}, f)

        with patch("src.l1_merkle.FREEZE_MERKLE_ROOT_PATH", g["merkle_path"]), \
             patch("src.l1_merkle.FREEZE_POINTER_PATH", g["pointer_path"]):
            with pytest.raises(RuntimeError, match="Merkle root mismatch.*computed vs stored"):
                validate_merkle_root("freeze", g["entries"])

    def test_merkle_root_vs_pointer_mismatch(self, tmp_path):
        """§6 — Merkle root file correct but pointer disagrees → HARD STOP."""
        g = _build_full_governance(tmp_path)
        # Pointer has wrong expected_merkle_root.
        bad_pointer = _make_pointer(
            g["pointer_path"],
            active_epoch_id="2",
            ledger_entry_hash=g["entries"][-1]["entry_hash"],
            expected_merkle_root="wrong_root_in_pointer",
        )

        with patch("src.l1_merkle.FREEZE_MERKLE_ROOT_PATH", g["merkle_path"]), \
             patch("src.l1_merkle.FREEZE_POINTER_PATH", g["pointer_path"]):
            with pytest.raises(RuntimeError, match="Merkle root mismatch.*computed vs pointer"):
                validate_merkle_root("freeze", g["entries"])

    def test_missing_merkle_root_file(self, tmp_path):
        """§6 — Missing Merkle root file → HARD STOP. No auto-generation."""
        g = _build_full_governance(tmp_path)
        g["merkle_path"].unlink()

        with patch("src.l1_merkle.FREEZE_MERKLE_ROOT_PATH", g["merkle_path"]), \
             patch("src.l1_merkle.FREEZE_POINTER_PATH", g["pointer_path"]):
            with pytest.raises(RuntimeError, match="Merkle root file missing"):
                validate_merkle_root("freeze", g["entries"])

    def test_extra_keys_in_merkle_file(self, tmp_path):
        """§6 — Extra keys in Merkle root file → HARD STOP."""
        g = _build_full_governance(tmp_path)
        with open(g["merkle_path"], "w") as f:
            json.dump({"merkle_root": g["root"], "extra": "rogue"}, f)

        with patch("src.l1_merkle.FREEZE_MERKLE_ROOT_PATH", g["merkle_path"]), \
             patch("src.l1_merkle.FREEZE_POINTER_PATH", g["pointer_path"]):
            with pytest.raises(RuntimeError, match="unexpected keys"):
                validate_merkle_root("freeze", g["entries"])

    def test_valid_merkle_passes(self, tmp_path):
        """§6 — Valid Merkle root (computed == stored == pointer) passes."""
        g = _build_full_governance(tmp_path)

        with patch("src.l1_merkle.FREEZE_MERKLE_ROOT_PATH", g["merkle_path"]), \
             patch("src.l1_merkle.FREEZE_POINTER_PATH", g["pointer_path"]):
            # Should not raise.
            validate_merkle_root("freeze", g["entries"])


# ---------------------------------------------------------------------------
# Canonical SHA256 Tests
# ---------------------------------------------------------------------------

class TestCanonicalSHA256:

    def test_deterministic(self):
        """Canonical SHA256 is deterministic regardless of key insertion order."""
        obj_a = {"b": "2", "a": "1"}
        obj_b = {"a": "1", "b": "2"}
        assert canonical_sha256(obj_a) == canonical_sha256(obj_b)

    def test_no_whitespace_variance(self):
        """Canonical JSON uses minimal separators — no whitespace."""
        import json
        obj = {"key": "value"}
        canonical = json.dumps(obj, sort_keys=True, separators=(",", ":"))
        assert " " not in canonical
