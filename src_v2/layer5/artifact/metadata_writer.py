"""
LAYER-5 METADATA WRITER
Generates mandatory sidecar metadata for L5 artifacts.
"""
import json
import hashlib
import os

class MetadataWriter:
    @staticmethod
    def write(
        artifact_path: str,
        constitution_version: str,
        universe_snapshot_version: str,
        freeze_timestamp_ms: int,
        freeze_timestamp_utc: str,
        upstream_hashes: dict,
        code_identity_hash: str,
        environment_hash: str,
        execution_registry_hash: str
    ) -> str:
        """
        Generates and writes a meta.json sidecar for the artifact.
        Returns the artifact SHA256.
        """
        # 1) Compute Artifact Hash
        sha256 = hashlib.sha256()
        with open(artifact_path, "rb") as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        artifact_sha256 = sha256.hexdigest()
        
        # 2) Construct Metadata
        metadata = {
            "artifact_sha256": artifact_sha256,
            "constitution_version": constitution_version,
            "universe_snapshot_version": universe_snapshot_version,
            "freeze_timestamp": freeze_timestamp_ms,
            "freeze_timestamp_utc": freeze_timestamp_utc,
            "upstream_artifact_hashes": upstream_hashes,
            "code_identity_hash": code_identity_hash,
            "environment_hash": environment_hash,
            "execution_registry_hash": execution_registry_hash
        }
        
        # 3) Null enforcement for mandatory fields
        for k, v in metadata.items():
            if v is None:
                raise ValueError(f"Metadata field '{k}' cannot be null.")

        # 4) Write Sidecar
        meta_filename = f"artifact__{artifact_sha256}.meta.json"
        meta_path = os.path.join(os.path.dirname(artifact_path), meta_filename)
        
        with open(meta_path, "w") as f:
            json.dump(metadata, f, indent=2, sort_keys=True)
            
        return artifact_sha256
