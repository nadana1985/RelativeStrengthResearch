import hashlib
import glob
import os

def compute_v2_code_hash(directory_path: str) -> str:
    """
    Computes a deterministic SHA256 over all .py files in a directory tree.
    Hashes both relative filenames and file contents.
    """
    # Use recursive glob to capture all subdirectories in src_v2
    search_pattern = os.path.join(directory_path, "**", "*.py")
    py_files = sorted(glob.glob(search_pattern, recursive=True))
    
    hasher = hashlib.sha256()
    for fp in py_files:
        if "__pycache__" in fp:
            continue
        with open(fp, 'rb') as f:
            # Normalize to forward slashes for cross-platform determinism
            rel_name = os.path.relpath(fp, directory_path).replace("\\", "/")
            hasher.update(rel_name.encode('utf-8'))
            hasher.update(f.read())
            
    return hasher.hexdigest()
