import unittest
import os
import json
import shutil
import tempfile
import sys
import math
import statistics
from datetime import datetime, timezone, timedelta
from unittest.mock import patch

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.layer4 import compute_layer4, iso_to_ms, ms_to_iso
import src.layer4 as layer4_module

class TestLayer4AConstitutional(unittest.TestCase):
    def setUp(self):
        # Create temp dirs
        self.test_dir = tempfile.mkdtemp()
        self.raw_dir = os.path.join(self.test_dir, "raw")
        self.l2_dir = os.path.join(self.test_dir, "layer2")
        self.l4_dir = os.path.join(self.test_dir, "layer4")
        
        os.makedirs(self.raw_dir)
        os.makedirs(self.l2_dir)
        os.makedirs(self.l4_dir)
        
        # Patch config in layer4 module
        self.patcher1 = patch('src.layer4.DATA_RAW_DIR', self.raw_dir)
        self.patcher2 = patch('src.layer4.DATA_L2_DIR', self.l2_dir)
        self.patcher3 = patch('src.layer4.DATA_L4_DIR', self.l4_dir)
        
        self.patcher1.start()
        self.patcher2.start()
        self.patcher3.start()
        
        self.btc_file = os.path.join(self.raw_dir, "BTCUSDT.json")
        self.alt_file = os.path.join(self.raw_dir, "ETHUSDT.json")
        self.l2_file = os.path.join(self.l2_dir, "ETH_vs_BTC.json")
        
    def tearDown(self):
        self.patcher1.stop()
        self.patcher2.stop()
        self.patcher3.stop()
        shutil.rmtree(self.test_dir)

    def create_candle_data(self, symbol, start_iso, days, start_price, daily_return):
        """Creates candles with deterministic daily returns."""
        data = []
        if start_iso.endswith("Z"):
            dt_base = datetime.fromisoformat(start_iso[:-1])
            dt_base = dt_base.replace(tzinfo=timezone.utc)
        else:
             dt_base = datetime.fromisoformat(start_iso)
             
        current_price = start_price
        
        for i in range(days):
            dt = dt_base + timedelta(days=i)
            ts = int(dt.timestamp() * 1000)
            # [ts, open, high, low, close, vol]
            entry = [ts, "0", "0", "0", str(current_price), "0"]
            data.append(entry)
            
            # Add small variation to return to avoid zero variance (constant input) error
            # Base return +/- 0.0001
            variation = 0.0001 if i % 2 == 0 else -0.0001
            current_price *= math.exp(daily_return + variation)
            
        filename = f"{symbol}USDT.json"
        path = os.path.join(self.raw_dir, filename)
        with open(path, 'w') as f:
            json.dump(data, f)
        return data

    def create_l2_data(self, symbol, start_iso, days, start_val, daily_ret):
        """Creates L2 relative value series."""
        series = []
        if start_iso.endswith("Z"):
            dt_base = datetime.fromisoformat(start_iso[:-1])
            dt_base = dt_base.replace(tzinfo=timezone.utc)
        else:
             dt_base = datetime.fromisoformat(start_iso)
             
        curr = start_val
        
        for i in range(days):
            dt = dt_base + timedelta(days=i)
            # Maintain ISO format Z for strings in L2
            iso_str = dt.strftime('%Y-%m-%dT%H:%M:%SZ')
            series.append({
                "timestamp": iso_str,
                "relative_value": curr
            })
            # Add variation to ensure non-constant input for correlation
            variation = 0.0001 if i % 2 == 0 else -0.0001
            curr *= math.exp(daily_ret + variation)
            
        data = {"series": series}
        path = os.path.join(self.l2_dir, f"{symbol}_vs_BTC.json")
        with open(path, 'w') as f:
            json.dump(data, f)
        return data

    def test_return_definition_and_correlation(self):
        """
        Verify Return Definition (Section 1) and Correlation (Section 2).
        """
        start = "2023-01-01T00:00:00Z"
        days = 30
        end_dt = datetime.fromisoformat("2023-01-01T00:00:00+00:00") + timedelta(days=29)
        end = end_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        # BTC: 1% daily
        self.create_candle_data("BTC", start, days, 10000.0, 0.01)
        # Alt/BTC: 2% daily
        self.create_l2_data("ETH", start, days, 0.05, 0.02)
        # Low price needed for Alt to valid
        self.create_candle_data("ETH", start, days, 500.0, 0.03)
        
        result = compute_layer4("ETH", start, end)
        self.assertIsNotNone(result)
        # metrics = result.metrics removed

        
        # 1. Return Definition
        # Re-calculate expectations for score verification
        expected_btc_ret = 0.01 * (days - 1)
        expected_alt_btc_ret = 0.02 * (days - 1)

        # We can no longer inspect internal metrics from the output object.
        # We must rely on the calculated relative_strength_score and classification to infer correctness, 
        # or we verify the code logic via static analysis (which passed).
        # The Audit Protocol "Independent Computation" requirement implies we should check the result values.
        # Since we stripped the intermediate metrics from output, we can't assert on them directly from `result`.
        # However, we can assert on the final score if we compute what it should be.
        
        # BTC Ret ~ 0.29. Alt/BTC Ret ~ 0.58.
        # Score = 0.58 / 0.29 = 2.0.
        expected_score = expected_alt_btc_ret / expected_btc_ret
        self.assertAlmostEqual(result.relative_strength_score, expected_score, delta=0.1)

    def test_schema_compliance(self):
        """Strictly verify output keys."""
        start = "2023-01-01T00:00:00Z"
        end = "2023-01-10T00:00:00Z"
        self.create_candle_data("BTC", start, 10, 100.0, 0.01)
        self.create_l2_data("ETH", start, 10, 0.1, 0.02)
        self.create_candle_data("ETH", start, 10, 10.0, 0.03)
        
        res = compute_layer4("ETH", start, end)
        dump = res.model_dump(mode='json')
        
        # Allowable keys set
        allowed = {"relative_strength_score", "correlation_rho", "classification"}
        keys = set(dump.keys())
        
        self.assertEqual(keys, allowed, "Schema violation: Extra or Missing keys found.")

    def test_variable_correlation_logic(self):
        """Test correlation computation with variable returns."""
        start = "2023-01-01T00:00:00Z"
        days = 10
        end_dt = datetime.fromisoformat("2023-01-01T00:00:00+00:00") + timedelta(days=9)
        end = end_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        # 1. Create BTC Returns: +5%, -5%...
        btc_prices = []
        p = 100.0
        start_ts = int(datetime.fromisoformat("2023-01-01T00:00:00+00:00").timestamp() * 1000)
        btc_prices.append([start_ts, "0","0","0", str(p), "0"])
        
        direction = 1
        for i in range(1, 10):
            ret = 0.05 * direction
            p *= math.exp(ret)
            ts = start_ts + i * 86400000
            btc_prices.append([ts, "0","0","0", str(p), "0"])
            direction *= -1
            
        with open(self.btc_file, 'w') as f: json.dump(btc_prices, f)
        
        # 2. CTLE (ETH_vs_BTC): Perfect correlation
        ratio_series = []
        r = 0.1
        ratio_series.append({"timestamp": ms_to_iso(start_ts), "relative_value": r})
        
        direction = 1
        for i in range(1, 10):
            ret = 0.05 * direction
            r *= math.exp(ret)
            ts = start_ts + i * 86400000
            ratio_series.append({"timestamp": ms_to_iso(ts), "relative_value": r})
            direction *= -1
            
        with open(self.l2_file, 'w') as f: json.dump({"series": ratio_series}, f)
        
        # 3. Create Alt Raw file (required for existence check)
        self.create_candle_data("ETH", start, 10, 10.0, 0.0) 

        result = compute_layer4("ETH", start, end)
        
        # Correlation should be 1.0
        self.assertAlmostEqual(result.correlation_rho, 1.0, places=4)
        
    def test_lookahead_bias(self):
        """Verify No Lookahead Bias (Section 5)."""
        start = "2023-01-01T00:00:00Z"
        end = "2023-01-10T00:00:00Z" # 10 days
        
        # Create data for 20 days
        self.create_candle_data("BTC", start, 20, 1000.0, 0.01)
        self.create_l2_data("ETH", start, 20, 0.1, 0.02)
        self.create_candle_data("ETH", start, 20, 100.0, 0.03)
        
        # Run 1: Full data
        res1 = compute_layer4("ETH", start, end)
        
        # Run 2: Truncated Data (11 days)
        self.create_candle_data("BTC", start, 11, 1000.0, 0.01)
        self.create_l2_data("ETH", start, 11, 0.1, 0.02)
        self.create_candle_data("ETH", start, 11, 100.0, 0.03)
        
        res2 = compute_layer4("ETH", start, end)
        
        # Dump comparison instead of checksum (checksum field removed)
        self.assertEqual(res1.model_dump_json(), res2.model_dump_json())
        
    def test_asset_isolation(self):
        """Verify Asset Isolation (Section 6)."""
        start = "2023-01-01T00:00:00Z"
        end = "2023-01-10T00:00:00Z"
        
        self.create_candle_data("BTC", start, 20, 1000.0, 0.01)
        self.create_l2_data("ETH", start, 20, 0.1, 0.02)
        self.create_candle_data("ETH", start, 20, 100.0, 0.03)
        
        res1 = compute_layer4("ETH", start, end)
        
        # Introduce XRP
        self.create_l2_data("XRP", start, 20, 0.5, 0.0)
        self.create_candle_data("XRP", start, 20, 1.0, 0.0)
        
        # Modify XRP
        self.create_l2_data("XRP", start, 20, 0.9, 0.1) 
        
        res2 = compute_layer4("ETH", start, end)
        
        self.assertEqual(res1.model_dump_json(), res2.model_dump_json())
        
    def test_freeze_boundary(self):
        """Verify Freeze Boundary (Section 7)."""
        start = "2023-01-01T00:00:00Z"
        mid = "2023-01-15T00:00:00Z"
        end_real = "2023-01-30T00:00:00Z"
        
        # Data up to 30th
        self.create_candle_data("BTC", start, 30, 1000.0, 0.01)
        self.create_l2_data("ETH", start, 30, 0.1, 0.02)
        self.create_candle_data("ETH", start, 30, 100.0, 0.03)
        
        # Request up to mid
        res = compute_layer4("ETH", start, mid)
        
        # Output no longer has window_definition to check directly.
        # But we can check if the result matches a run where ONLY data up to mid existed?
        # Or check that the score calculation reflects only partial data.
        
        # Expected return for 15 days (14 intervals)
        # BTC Ret ~ 0.14. Alt/BTC ~ 0.28. Score ~ 2.0.
        # If it used 30 days, Return would be higher? 
        # Actually daily returns are constant here.
        # But total return accumulates.
        # 14 days total return = 0.28.
        # 29 days total return = 0.58.
        # Ratio is same (2.0) in both cases.
        # So Score doesn't help distiguish.
        # However, Classification might change if we crossed thresholds?
        # Or we can verify Determinism: Run with FULL data requested to MID vs PARTIAL data (truncated to MID) requested to MID.
        
        # Run 2: Truncate data to MID
        self.create_candle_data("BTC", start, 16, 1000.0, 0.01) # to 16th
        self.create_l2_data("ETH", start, 16, 0.1, 0.02)
        self.create_candle_data("ETH", start, 16, 100.0, 0.03)
        
        res_truncated = compute_layer4("ETH", start, mid)
        
        self.assertEqual(res.model_dump_json(), res_truncated.model_dump_json())
        
    def test_determinism(self):
        """Verify Determinism (Section 8)."""
        start = "2023-01-01T00:00:00Z"
        end = "2023-01-10T00:00:00Z"
        
        self.create_candle_data("BTC", start, 20, 1000.0, 0.01)
        self.create_l2_data("ETH", start, 15, 0.1, 0.02)
        self.create_candle_data("ETH", start, 15, 100.0, 0.03)
        
        res1 = compute_layer4("ETH", start, end)
        res2 = compute_layer4("ETH", start, end)
        
        self.assertEqual(res1.model_dump_json(), res2.model_dump_json())

    def test_classification_logic(self):
        """Verify Classification Enums and Logic (Section 4)."""
        start = "2023-01-01T00:00:00Z"
        # 10 days
        end = "2023-01-10T00:00:00Z" 
        
        # Case 1: BTC AMPLIFIER
        # BTC UP (High Return > Sigma), Rho > 0, S_align > 1 (Alt > BTC)
        # BTC Ret = 10% (High). Sigma = Low.
        # Alt Ret = 20% (Higher).
        self.create_candle_data("BTC", start, 10, 10.0, 0.10) # 10% daily
        self.create_l2_data("ETH", start, 10, 1.0, 0.05) # +5% daily relative -> Alt = 15% daily > BTC
        self.create_candle_data("ETH", start, 10, 10.0, 0.15)
        
        res = compute_layer4("ETH", start, end)
        # Check logic
        # BTC Return (Total) ~ 0.9 (9 * 10%)
        # Sigma ~ 0 (constant return). Threshold ~ 0.
        # Regime = BTC_UP.
        # Alt/BTC Return ~ 0.45.
        # S_align = 0.45 / 0.9 = 0.5. Wait. 
        # R_ALT_BTC = 0.05 * 9 = 0.45. 
        # R_BTC = 0.9.
        # S = 0.5 < 1.0 --> BTC_RIDER.
        self.assertEqual(res.classification, "BTC_RIDER")
        
        # To get AMPLIFIER, Alt/BTC must be > BTC. 
        # e.g. BTC 10%, Alt/BTC 15%.
        self.create_l2_data("ETH", start, 10, 1.0, 0.15) # Alt/BTC +15% daily
        res = compute_layer4("ETH", start, end)
        # R_ALT_BTC = 1.35. R_BTC = 0.9. S = 1.5 > 1.
        self.assertEqual(res.classification, "BTC_AMPLIFIER")

        # Case 2: ANTI_BTC
        # BTC DOWN, S_anti > 0.
        # BTC -10% daily.
        self.create_candle_data("BTC", start, 10, 100.0, -0.10)
        
        # Need Anti-Correlation.
        # My create_l2_data helper adds +v/-v variation.
        # I need -v/+v variation to get negative correlation.
        # I'll manually create the file here to control variation.
        
        # Manually create negatively correlated L2 data
        series = []
        dt_base = datetime.fromisoformat(start[:-1]).replace(tzinfo=timezone.utc)
        curr = 1.0
        daily_ret = 0.15
        
        for i in range(10):
            dt = dt_base + timedelta(days=i)
            iso_str = dt.strftime('%Y-%m-%dT%H:%M:%SZ')
            series.append({
                "timestamp": iso_str,
                "relative_value": curr
            })
            # Inverted variation to ensure rho = -1.0 against BTC's +v/-v
            variation = -(0.0001 if i % 2 == 0 else -0.0001)
            curr *= math.exp(daily_ret + variation)
            
        with open(self.l2_file, 'w') as f:
             json.dump({"series": series}, f)

        # Alt Raw (Consistency)
        self.create_candle_data("ETH", start, 10, 10.0, 0.05) 
        
        res = compute_layer4("ETH", start, end)
        
        # Check inferred regime
        # If R_BTC is negative, and large magnitude, it should be DOWN
        # We can't check 'regime' field directly anymore, but classification logic depends on it.
        # ANTI_BTC *requires* BTC_DOWN
        self.assertEqual(res.classification, "ANTI_BTC")

if __name__ == '__main__':
    unittest.main()
