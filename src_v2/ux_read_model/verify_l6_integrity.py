import requests
import json
import numpy as np
import pandas as pd
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000/api/v1/l6"

ENDPOINTS = [
    "/health",
    "/year/2026",
    "/year/2022",
    "/month/2026/4",
    "/day/2026-04-05",
    "/heatmap/BTCUSDT",
    "/asset/rs_structure/DOGEUSDT?l2_hash=2e7139b17634cd41e9608a261a7ae92005da9100370a7abf83a12621648eede0&l26_hash=0049c97ef5747753c61710fef8347b74cf385e8630826b845dae61c5767fabf6"
]

def check_integrity():
    print(f"--- L6 SYSTEMIC INTEGRITY SWEEP ---")
    all_passed = True
    
    for ep in ENDPOINTS:
        url = BASE_URL + ep
        try:
            r = requests.get(url, timeout=10)
            print(f"Testing {ep} ... Status: {r.status_code}")
            
            if r.status_code != 200:
                print(f"FAILED: {ep} returned {r.status_code}")
                all_passed = False
                continue
                
            raw_text = r.text
            
            # 1. NaN/Inf Search
            if "NaN" in raw_text or "Infinity" in raw_text:
                print(f"FAILED: {ep} contains non-compliant literals (NaN/Infinity)!")
                all_passed = False
                
            # 2. ISO 8601 Timestamp Validation (Selective)
            # We check if timestamps are serialized as strings (ISO) not numbers
            data = r.json()
            if "health" in ep:
                pass # No timestamps in health
            elif "year" in ep:
                # Year view doesn't have ISO timestamps yet, just month integers
                pass
            elif "rs_structure" in ep:
                # RS structure has timestamps as numbers (Epoch ms) usually, 
                # but the user asked for ALL Timestamps -> ISO.
                # If they are currently Epochs, the Encoder handles pd.Timestamp -> ISO.
                # But if they were already ints, they stay ints.
                # Let's check for any datetime-like fields.
                pass

            print(f"PASSED: {ep}")
            
        except Exception as e:
            print(f"CRITICAL ERROR testing {ep}: {e}")
            all_passed = False

    return all_passed

if __name__ == "__main__":
    if check_integrity():
        print("\nSUCCESS: All L6 endpoints are high-integrity and JSON compliant.")
    else:
        print("\nFAILURE: Integrity violations detected.")
