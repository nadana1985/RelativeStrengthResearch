import os
import json
import hashlib
import sys
import datetime
import argparse
import pandas as pd
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

TIMELINE_SCHEMA_VERSION = "1.0"

LAYER_DIRECTORIES = {
    "LAYER1": "data/raw_production",
    "LAYER2": "data/derived/layer2",
    "LAYER2_6": "data/derived/layer2_6",
    "LAYER2_7": "data/derived/layer2_7",
    "LAYER2_8": "data/derived/layer2_8_extremes",
    "LAYER4B": "data/derived/layer5_ctle",
    "LAYER5": "data/derived/layer5"
}

PIPELINE_LAYER_ORDER = [
    "LAYER1", "LAYER2", "LAYER2_6", "LAYER2_7", "LAYER2_8", "LAYER4B", "LAYER5"
]

MULTI_ARTIFACT_LAYERS = ["LAYER1", "LAYER2", "LAYER2_6", "LAYER2_7", "LAYER2_8"]
SINGLE_ARTIFACT_LAYERS = ["LAYER4B", "LAYER5"]

def get_file_stats(path: str):
    """Reads file once to compute hash and row count."""
    sha256 = hashlib.sha256()
    row_count = 0
    
    with open(path, "rb") as f:
        content = f.read()
        sha256.update(content)
        
        if path.endswith(".json"):
            try:
                # Optimized for speed: only parse if it's a reasonably small file
                # or if we really need the row count.
                data = json.loads(content)
                if isinstance(data, list):
                    row_count = len(data)
                elif isinstance(data, dict):
                    if "data" in data and isinstance(data["data"], list):
                        row_count = len(data["data"])
                    elif "timestamps" in data and isinstance(data["timestamps"], list):
                        row_count = len(data["timestamps"])
                    else:
                        row_count = 1
                else:
                    row_count = 1
            except:
                row_count = 0
        elif path.endswith(".parquet"):
            # Parquet is harder to count without full parse, but we have few parquet files
            df = pd.read_parquet(path)
            row_count = len(df)
            
    return sha256.hexdigest(), row_count

def get_layer_artifacts(layer: str):
    """Discovers artifacts for a layer with safety guards and extension filtering."""
    rel_path = LAYER_DIRECTORIES.get(layer)
    if not rel_path:
        raise RuntimeError(f"Unknown layer: {layer}")
    
    layer_dir = os.path.join(PROJECT_ROOT, rel_path)
    if not os.path.exists(layer_dir):
        raise RuntimeError(f"Missing layer directory: {layer_dir}")
    
    # Filter hidden files, meta files, and only allow .json/.parquet
    # Also ignore anything starting with '.'
    files = [
        f for f in os.listdir(layer_dir)
        if not f.startswith(".") 
        and not f.endswith(".meta.json")
        and (f.endswith(".json") or f.endswith(".parquet"))
    ]
    
    if not files:
        raise RuntimeError(f"No valid artifacts found for layer: {layer}")
    
    return sorted(files), layer_dir

def get_layer_stats():
    results = {}
    for layer in PIPELINE_LAYER_ORDER:
        filenames, layer_dir = get_layer_artifacts(layer)
        
        print(f"Processing {layer}: {len(filenames)} files...")
        
        symbol_count = len(filenames)
        total_rows = 0
        layer_hashes = []

        for i, filename in enumerate(filenames):
            f_path = os.path.join(layer_dir, filename)
            file_hash, row_count = get_file_stats(f_path)
            layer_hashes.append(file_hash)
            total_rows += row_count
            if (i + 1) % 100 == 0:
                print(f"  ...handled {i+1} files")

        # Collective hash for the layer state (unchanged algorithm for SIAP compatibility)
        layer_hash = hashlib.sha256("".join(layer_hashes).encode('utf-8')).hexdigest()

        layer_data = {
            "artifact_path": LAYER_DIRECTORIES[layer] + "/",
            "symbol_count": symbol_count,
            "row_count": total_rows,
            "layer_hash": layer_hash
        }

        # Artifact Reference Strategy
        if layer in MULTI_ARTIFACT_LAYERS:
            layer_data["artifact_count"] = len(filenames)
            layer_data["artifact_sample"] = filenames[0] # min(sorted)
        elif layer in SINGLE_ARTIFACT_LAYERS:
            layer_data["artifact_file"] = filenames[0]

        # LAYER5 specific leader extraction
        if layer == "LAYER5":
            # Use the first (and only) file
            f_path = os.path.join(layer_dir, filenames[0])
            df = pd.read_parquet(f_path)
            if 'structural_rank' in df.columns and 'symbol' in df.columns:
                latest_date = df['date'].max()
                # structural_rank 1.0 is the top asset
                leaders = df[df['date'] == latest_date].sort_values('structural_rank', ascending=True).head(10)
                layer_data["leaders"] = leaders[['symbol', 'structural_rank']].to_dict(orient='records')

        results[layer] = layer_data

    return results

def get_siap_info():
    snap_dir = os.path.join(PROJECT_ROOT, "governance", "snapshots")
    if not os.path.exists(snap_dir):
        return "UNKNOWN", "UNKNOWN"
    import glob
    snaps = sorted(glob.glob(os.path.join(snap_dir, "siap_snapshot__*.json")), key=os.path.getmtime)
    if snaps:
        with open(snaps[-1], "r", encoding="utf-8") as f:
            snap = json.load(f)
            return snap.get("system_hash"), snap.get("timestamp_utc")
    return "UNKNOWN", "UNKNOWN"

def generate(run_id=None, timestamp_utc=None):
    now = datetime.datetime.now(datetime.timezone.utc)
    if not run_id:
        run_id = now.strftime("%Y-%m-%dT%H-%M-%S")
    if not timestamp_utc:
        timestamp_utc = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    print(f"Generating Pipeline State Timeline Snapshot for Run ID: {run_id}")

    system_hash, siap_ts = get_siap_info()
    layer_stats = get_layer_stats()

    payload = {
        "timeline_schema_version": TIMELINE_SCHEMA_VERSION,
        "run_id": run_id,
        "timestamp_utc": timestamp_utc,
        "pipeline_layer_order": PIPELINE_LAYER_ORDER,
        "system_hash": system_hash,
        "siap_snapshot_timestamp_utc": siap_ts,
        "layers": layer_stats
    }

    out_dir = os.path.join(PROJECT_ROOT, "governance", "pipeline_state")
    os.makedirs(out_dir, exist_ok=True)

    out_path = os.path.join(out_dir, f"pipeline_state__{run_id}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=True)

    print(f"Pipeline State Snapshot created: {out_path}")
    return out_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", help="Explicit run ID for the snapshot")
    parser.add_argument("--timestamp", help="Explicit UTC timestamp for the snapshot")
    args = parser.parse_args()
    
    generate(run_id=args.run_id, timestamp_utc=args.timestamp)
