"""
L1 Container Enforcement Unit Tests — SYSTEM_INVARIANTS_v1.5 §1 & §12
"""
import os
import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from src.l1_container_enforcement import validate_l1_container_environment

@pytest.fixture
def mock_env():
    # Setup a perfectly valid environment configuration first
    with patch.dict(os.environ, {
        "L1_IMAGE_SHA": "valid_sha",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
        "PYTHONHASHSEED": "0",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
    }):
        yield


@pytest.fixture
def mock_manifest_file(tmp_path):
    manifest_data = {
        "image_sha256": "valid_sha",
        "architecture": "test_arch",
        "python_version": "3.13.4",
        "numpy_version": "2.1.1",
        "blas_name": "scipy-openblas",
        "blas_version": "0.3.27"
    }
    manifest_path = tmp_path / "container_manifest.json"
    manifest_path.write_text(json.dumps(manifest_data))
    
    with patch("src.l1_container_enforcement.MANIFEST_PATH", manifest_path):
        yield manifest_path


@pytest.fixture
def base_mocks():
    import sys
    
    class MockFlags:
        hash_randomization = 0
        
    with patch("src.l1_container_enforcement._is_running_in_container", return_value=True), \
         patch("platform.machine", return_value="test_arch"), \
         patch("platform.python_version", return_value="3.13.4"), \
         patch("numpy.__version__", "2.1.1"), \
         patch.object(sys, "flags", MockFlags()):
         
        # Mock numpy.show_config
        with patch("numpy.show_config") as mock_show_config:
            mock_show_config.return_value = {
                "Build Dependencies": {
                    "blas": {
                        "name": "scipy-openblas",
                        "version": "0.3.27"
                    }
                }
            }
            yield


class TestContainerEnforcement:

    def test_running_outside_container_fails(self, mock_env, mock_manifest_file, base_mocks):
        """§1/§12 — Execution on bare metal host immediately aborts."""
        with patch("src.l1_container_enforcement._is_running_in_container", return_value=False):
            with pytest.raises(RuntimeError, match="outside of approved container context"):
                validate_l1_container_environment()

    def test_missing_manifest_fails(self, mock_env, tmp_path, base_mocks):
        """§12 — Manifest omission is a fatal violation."""
        with patch("src.l1_container_enforcement.MANIFEST_PATH", tmp_path / "missing.json"):
            with pytest.raises(RuntimeError, match="Missing container manifest"):
                validate_l1_container_environment()

    def test_unsealed_manifest_fails(self, mock_env, mock_manifest_file, base_mocks):
        """§12 — Placeholder digests (< >) cannot be executed."""
        data = json.loads(mock_manifest_file.read_text())
        data["image_sha256"] = "<L1_IMAGE_SHA_PLACEHOLDER>"
        mock_manifest_file.write_text(json.dumps(data))
        
        with pytest.raises(RuntimeError, match="not sealed"):
            validate_l1_container_environment()

    def test_missing_env_sha_fails(self, mock_env, mock_manifest_file, base_mocks):
        """§12 — The environment must have the image SHA baked in."""
        with patch.dict(os.environ, {"L1_IMAGE_SHA": ""}):
            with pytest.raises(RuntimeError, match="L1_IMAGE_SHA environment variable missing"):
                validate_l1_container_environment()

    def test_mismatched_sha_fails(self, mock_env, mock_manifest_file, base_mocks):
        """§12 — A runtime image hash mismatch means the wrong container is running."""
        with patch.dict(os.environ, {"L1_IMAGE_SHA": "wrong_sha"}):
            with pytest.raises(RuntimeError, match="Container image SHA mismatch"):
                validate_l1_container_environment()

    def test_wrong_architecture_fails(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — Architecture explicitly tracked to prevent mathematical divergences."""
        with patch("platform.machine", return_value="arm64"):
            with pytest.raises(RuntimeError, match="Architecture mismatch"):
                validate_l1_container_environment()

    def test_thread_environment_fails(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — MKL_NUM_THREADS and friends must be locked to 1."""
        with patch.dict(os.environ, {"OMP_NUM_THREADS": "8"}):
            with pytest.raises(RuntimeError, match="OMP_NUM_THREADS must be '1'"):
                validate_l1_container_environment()

    def test_hashseed_fails(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — PYTHONHASHSEED must be 0 for deterministic execution."""
        with patch.dict(os.environ, {"PYTHONHASHSEED": "random"}):
            with pytest.raises(RuntimeError, match="PYTHONHASHSEED must be '0'"):
                validate_l1_container_environment()

    def test_wrong_python_version(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — Exact python minor/patch version enforcement."""
        with patch("platform.python_version", return_value="3.11.0"):
            with pytest.raises(RuntimeError, match="Python version mismatch"):
                validate_l1_container_environment()

    def test_wrong_numpy_version(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — Exact NumPy version pinned against manifest."""
        with patch("numpy.__version__", "1.26.4"):
            with pytest.raises(RuntimeError, match="NumPy version mismatch"):
                validate_l1_container_environment()

    def test_wrong_blas_backend(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — Prevents backend swapping (Intel MKL vs OpenBLAS vs Accelerate)."""
        with patch("numpy.show_config") as mock_show_config:
            mock_show_config.return_value = {
                "Build Dependencies": {
                    "blas": {"name": "mkl", "version": "0.3.27"}
                }
            }
            with pytest.raises(RuntimeError, match="BLAS backend mismatch"):
                validate_l1_container_environment()

    def test_wrong_blas_version(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — Prevents silent BLAS version upgrades that may alter subtle numerics."""
        with patch("numpy.show_config") as mock_show_config:
            mock_show_config.return_value = {
                "Build Dependencies": {
                    "blas": {"name": "scipy-openblas", "version": "0.3.28"}
                }
            }
            with pytest.raises(RuntimeError, match="BLAS backend version mismatch"):
                validate_l1_container_environment()

    def test_hash_randomization(self, mock_env, mock_manifest_file, base_mocks):
        """§1 — sys.flags.hash_randomization must be exactly 0."""
        # Using sys module mock inside the function directly avoids global pollution
        import sys
        
        # We need a custom mock class because sys.flags is an object, not a dict
        class MockFlags:
            hash_randomization = 1
            
        with patch.object(sys, "flags", MockFlags()):
            with pytest.raises(RuntimeError, match="Python hash randomization is active"):
                validate_l1_container_environment()

    def test_perfect_compliance_passes(self, mock_env, mock_manifest_file, base_mocks):
        """§1/§12 — Strict match yields no errors."""
        # Should not raise
        validate_l1_container_environment()
