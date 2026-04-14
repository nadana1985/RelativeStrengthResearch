
import sys
import os
import json
import tempfile
import shutil
from pathlib import Path

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from layer2.computation import compute_layer2, get_btc_window_definition

def create_dummy_data(folder, filename, data):
    path = os.path.join(folder, filename)
    normalized_data = []
    for ts, close in data.items():
        # [time, open, high, low, close, vol, ...]
        entry = [ts, 100, 105, 95, close, 1000, 0, 0, 0, 0, 0, 0]
        normalized_data.append(entry)
    
    with open(path, 'w') as f:
        json.dump(normalized_data, f)
    return path

def run_tests():
    print("Starting Layer 2 Audit Tests...")
    
    with tempfile.TemporaryDirectory() as tmp_dir:
        print(f"Temporary workspace: {tmp_dir}")
        
        # Setup Data
        btc_data = {1000000000000: 50000.0, 1000000001000: 51000.0, 1000000002000: 52000.0}
        eth_data = {1000000000000: 3000.0, 1000000001000: 3100.0, 1000000002000: 3200.0}
        sol_data = {1000000000000: 100.0, 1000000001000: 110.0, 1000000002000: 120.0}
        
        btc_path = create_dummy_data(tmp_dir, "BTCUSDT.json", btc_data)
        eth_path = create_dummy_data(tmp_dir, "ETHUSDT.json", eth_data)
        sol_path = create_dummy_data(tmp_dir, "SOLUSDT.json", sol_data)
        
        btc_window = get_btc_window_definition(btc_path)
        
        # --- TEST 1: DETERMINISM ---
        print("\n[TEST 1] Determinism")
        out1 = compute_layer2("ETH", eth_path, btc_path, btc_window)
        out2 = compute_layer2("ETH", eth_path, btc_path, btc_window)
        
        # Serialize to ensure exact match including types/ordering
        out1_str = json.dumps(out1, sort_keys=True)
        out2_str = json.dumps(out2, sort_keys=True)
        
        if out1_str == out2_str and out1['integrity']['checksum'] == out2['integrity']['checksum']:
            print("PASS: Runs are identical and checksums match.")
        else:
            print("FAIL: Determinism mismatch.")
            print(f"Checksum 1: {out1['integrity']['checksum']}")
            print(f"Checksum 2: {out2['integrity']['checksum']}")
            return

        # --- TEST 2: BTC SENSITIVITY ---
        print("\n[TEST 2] BTC Sensitivity")
        # Modify BTC
        btc_data_mod = btc_data.copy()
        btc_data_mod[1000000001000] = 51001.0 # Small change
        btc_path_mod = create_dummy_data(tmp_dir, "BTCUSDT_MOD.json", btc_data_mod)
        btc_window_mod = get_btc_window_definition(btc_path_mod)
        
        out_eth_mod_btc = compute_layer2("ETH", eth_path, btc_path_mod, btc_window_mod)
        
        if out_eth_mod_btc['integrity']['checksum'] != out1['integrity']['checksum']:
            print("PASS: Output changed when BTC changed.")
        else:
            print("FAIL: Output did not change when BTC changed.")
            
        # Check specific value
        orig_val = out1['series'][1]['relative_value']
        new_val = out_eth_mod_btc['series'][1]['relative_value']
        if orig_val != new_val:
             print(f"Value confirmation: {orig_val} -> {new_val}")
        else:
             print("FAIL: Numeric value did not change.")

        # --- TEST 3: ISOLATION ---
        print("\n[TEST 3] Isolation (Cross-Asset No-Leakage)")
        # Baseline SOL output
        out_sol_baseline = compute_layer2("SOL", sol_path, btc_path, btc_window)
        
        # Modify ETH input (should NOT affect SOL)
        eth_data_mod = eth_data.copy()
        eth_data_mod[1000000001000] = 9999.0 
        eth_path_mod = create_dummy_data(tmp_dir, "ETHUSDT_MOD.json", eth_data_mod)
        
        # Re-run SOL computation
        out_sol_after_eth_change = compute_layer2("SOL", sol_path, btc_path, btc_window)
        
        if out_sol_baseline['integrity']['checksum'] == out_sol_after_eth_change['integrity']['checksum']:
             print("PASS: SOL output unaffected by ETH input change.")
        else:
             print("FAIL: SOL output changed when ETH changed!")
             
        # Baseline ETH output
        out_eth_baseline = compute_layer2("ETH", eth_path, btc_path, btc_window)
        
        # Modify SOL input (should NOT affect ETH)
        sol_data_mod = sol_data.copy()
        sol_data_mod[1000000001000] = 9999.0
        sol_path_mod = create_dummy_data(tmp_dir, "SOLUSDT_MOD.json", sol_data_mod)
        
        # Re-run ETH computation
        out_eth_after_sol_change = compute_layer2("ETH", eth_path, btc_path, btc_window)

        if out_eth_baseline['integrity']['checksum'] == out_eth_after_sol_change['integrity']['checksum']:
             print("PASS: ETH output unaffected by SOL input change.")
        else:
             print("FAIL: ETH output changed when SOL changed!")

        # --- TEST 4: FORMULA SENSITIVITY ---
        print("\n[TEST 4] Formula Sensitivity")
        # To test this without changing code, we can't easily injection-test the function as it uses constants.
        # However, the user wants to know if the CHECKSUM changes if the formula *object* changes.
        # Since 'formula' is part of the hashed object, it definitely will. 
        # But `compute_layer2` hardcodes the formula. 
        # Verification: The code `output_structure` includes `formula` dict. The hash covers `output_structure`.
        # Therefore, any change to formula dict changes hash. 
        # I will analytically confirm this PASS based on code inspection, as I cannot change the hardcoded constant from here without monkeypatching.
        # Actually, let's Monkeypatch for verification!
        import layer2.computation
        original_ver = layer2.computation.FORMULA_VER
        layer2.computation.FORMULA_VER = "v999.9"
        
        out_formula_change = compute_layer2("ETH", eth_path, btc_path, btc_window)
        layer2.computation.FORMULA_VER = original_ver # Restore
        
        if out_formula_change['integrity']['checksum'] != out1['integrity']['checksum']:
             print("PASS: Checksum changed when Formula Version changed.")
        else:
             print("FAIL: Checksum did NOT change when Formula Version changed.")

        # --- TEST 5: WINDOW SENSITIVITY ---
        print("\n[TEST 5] Window Sensitivity")
        # We can pass a different window definition to compute_layer2
        btc_window_mod = btc_window.copy()
        btc_window_mod["start_iso"] = "1900-01-01T00:00:00Z"
        
        out_window_change = compute_layer2("ETH", eth_path, btc_path, btc_window_mod)
        
        if out_window_change['integrity']['checksum'] != out1['integrity']['checksum']:
             print("PASS: Checksum changed when Window Definition changed.")
        else:
             print("FAIL: Checksum did NOT change when Window Definition changed.")

        print("\nAudit Tests Complete.")

if __name__ == "__main__":
    run_tests()
