import os
import json
import hashlib

class LineageGuard:
    def __init__(self):
        self.required_keys = {
            "symbol", 
            "layer", 
            "timestamp_utc", 
            "code_identity_hash",
            "upstream_dependency_hashes",
            "row_count",
            "schema_version",
            "artifact_sha256"
        }

    def _hash_file(self, filepath: str) -> str:
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def validate_artifact_lineage(self, artifact_path: str, target_timestamp: str, current_code_hash: str):
        """
        Validates the lineage of a single artifact before allowing a downstream read.
        """
        if not os.path.exists(artifact_path):
            raise FileNotFoundError(f"Artifact not found: {artifact_path}")
            
        is_json = artifact_path.endswith(".json")
        is_parquet = artifact_path.endswith(".parquet")
        
        if not (is_json or is_parquet):
             raise ValueError(f"Unsupported artifact format: {artifact_path}")
             
        meta_path = artifact_path.replace(".json", ".meta.json").replace(".parquet", ".meta.json")
        
        # 1. Verify .meta.json sidecar exists
        if not os.path.exists(meta_path):
             raise ValueError(f"CRITICAL LINEAGE FAILURE: Missing .meta.json sidecar for {artifact_path}")

        # 2. Extract and check metadata keys
        with open(meta_path, 'r') as mf:
            try:
                metadata = json.load(mf)
            except Exception:
                raise ValueError(f"CRITICAL LINEAGE FAILURE: Corrupted or unreadable metadata sidecar for {artifact_path}")
        
        actual_keys = set(metadata.keys())
        missing_keys = self.required_keys - actual_keys
        if missing_keys:
             raise ValueError(f"CRITICAL LINEAGE FAILURE: Artifact {os.path.basename(artifact_path)} missing required metadata keys: {missing_keys}")
             
        if metadata.get("timestamp_utc") != target_timestamp:
             raise ValueError(f"CRITICAL LINEAGE FAILURE: Timestamp mismatch for {artifact_path}")
             
        if metadata.get("code_identity_hash") != current_code_hash:
             raise ValueError(f"CRITICAL LINEAGE FAILURE: Code identity mismatch for {artifact_path}")
             
        # 3. Verify artifact hash integrity match
        stored_hash = metadata["artifact_sha256"]
        actual_hash = self._hash_file(artifact_path)
        if actual_hash != stored_hash:
             raise ValueError(f"CRITICAL INTEGRITY FAILURE: Hash mismatch for {artifact_path}. Expected {stored_hash}, got {actual_hash}")
             
        for dep_path, dep_hash in metadata.get("upstream_dependency_hashes", {}).items():
            if not os.path.exists(dep_path):
                raise ValueError(f"CRITICAL LINEAGE FAILURE: Upstream dependency not found: {dep_path}")
            comp_hash = self._hash_file(dep_path)
            if comp_hash != dep_hash:
                raise ValueError(f"CRITICAL LINEAGE FAILURE: Upstream dependency hash mismatch for {dep_path}. Expected {dep_hash}, got {comp_hash}")
                 
        return metadata

    def validate_upstream_requirements(self, required_artifacts: list, target_timestamp: str, current_code_hash: str):
        """
        Validates all upstream artifacts required for a computation step.
        """
        validated_metadata = {}
        for artifact_path in required_artifacts:
            validated_metadata[artifact_path] = self.validate_artifact_lineage(artifact_path, target_timestamp, current_code_hash)
        return validated_metadata
