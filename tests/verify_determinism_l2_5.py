import os
import hashlib
import sys

def calculate_md5(filepath):
    hash_md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def verify_directories(dir1, dir2):
    files1 = set(os.listdir(dir1))
    files2 = set(os.listdir(dir2))

    if files1 != files2:
        print(f"FAIL: File lists do not match.")
        print(f"In {dir1} but not {dir2}: {files1 - files2}")
        print(f"In {dir2} but not {dir1}: {files2 - files1}")
        return False

    print(f"File counts match: {len(files1)} files.")
    
    success = True
    for filename in files1:
        path1 = os.path.join(dir1, filename)
        path2 = os.path.join(dir2, filename)
        
        md5_1 = calculate_md5(path1)
        md5_2 = calculate_md5(path2)
        
        if md5_1 != md5_2:
            print(f"FAIL: Content mismatch for {filename}")
            success = False
            
    return success

if __name__ == "__main__":
    dir1 = "data/derived/layer2_5_run1"
    dir2 = "data/derived/layer2_5"
    
    if not os.path.exists(dir1) or not os.path.exists(dir2):
        print("One or both directories missing.")
        # If run2 hasn't finished, this will fail.
        sys.exit(1)
        
    if verify_directories(dir1, dir2):
        print("SUCCESS: Determinism Verified. Outputs are identical.")
        sys.exit(0)
    else:
        print("FAIL: Determinism Failed.")
        sys.exit(1)
