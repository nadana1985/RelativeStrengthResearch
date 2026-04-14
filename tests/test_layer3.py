
import unittest
from unittest.mock import MagicMock, patch
import json
import os
import sys

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.layer3 import BtcEnvironment, EbdLabel, classify_deviation, Layer3Pipeline

class TestLayer3EBD(unittest.TestCase):

    def test_enums_strictness(self):
        """Verify Enums match the contract EXACTLY."""
        expected_btc = {
            "BTC_FALLING", "BTC_FLAT", "BTC_CHOPPY", 
            "BTC_WEAK_UPTREND", "BTC_STRONG_WITH_DOMINANCE"
        }
        self.assertEqual(set(e.value for e in BtcEnvironment), expected_btc)

        expected_ebd = {
            "SURVIVOR", "ACCUMULATOR", "COMPOSED", 
            "LEADER", "ELITE_RS"
        }
        self.assertEqual(set(e.value for e in EbdLabel), expected_ebd)

    def test_classification_logic(self):
        """Verify the canonical expectation map logic."""
        
        # 1. SURVIVOR: BTC Falling + Strong R2M
        lbl = classify_deviation(BtcEnvironment.BTC_FALLING, r2m_score=2.0, alt_magnitude=0.0)
        self.assertEqual(lbl, EbdLabel.SURVIVOR)
        
        # 2. ACCUMULATOR: BTC Flat + Strong R2M + Positive Mag
        lbl = classify_deviation(BtcEnvironment.BTC_FLAT, r2m_score=2.0, alt_magnitude=0.05)
        self.assertEqual(lbl, EbdLabel.ACCUMULATOR)

        # 3. COMPOSED: BTC Choppy + Moderate R2M
        lbl = classify_deviation(BtcEnvironment.BTC_CHOPPY, r2m_score=1.2, alt_magnitude=0.02)
        self.assertEqual(lbl, EbdLabel.COMPOSED)

        # 4. LEADER: BTC Weak Uptrend + Outperformance
        lbl = classify_deviation(BtcEnvironment.BTC_WEAK_UPTREND, r2m_score=1.6, alt_magnitude=0.05)
        self.assertEqual(lbl, EbdLabel.LEADER)

        # 5. ELITE_RS: BTC Strong + Dominance + R2M
        lbl = classify_deviation(BtcEnvironment.BTC_STRONG_WITH_DOMINANCE, r2m_score=1.6, alt_magnitude=-0.01)
        self.assertEqual(lbl, EbdLabel.ELITE_RS)

        # 6. NULL CASES (Expected Behavior -> None)
        # BTC Falling + Weak Alt -> Expected -> None
        lbl = classify_deviation(BtcEnvironment.BTC_FALLING, r2m_score=0.5, alt_magnitude=-0.05)
        self.assertIsNone(lbl)
        
        # BTC Flat + Flat Alt -> Expected -> None
        lbl = classify_deviation(BtcEnvironment.BTC_FLAT, r2m_score=1.0, alt_magnitude=0.0)
        self.assertIsNone(lbl)

    @patch('src.layer3.Layer3Pipeline._load_btc_segments')
    @patch('os.path.exists')
    def test_pipeline_determinism(self, mock_exists, mock_load_btc):
        """Verify strictly deterministic output for identical inputs."""
        
        # Mock BTC Data
        mock_btc_data = [
            {"start_ts": 1000, "end_ts": 2000, "btc_environment_label": "BTC_FALLING"}
        ]
        mock_load_btc.return_value = mock_btc_data
        mock_exists.return_value = True # Pretend all files exist
        
        # Mock L2R Data (via file read patch)
        mock_l2r_content = json.dumps({
            "events": [
                {"timestamp": "1970-01-01T00:00:01.500Z", "r2m_score": 2.0, "alt_magnitude": 0.05}
            ]
        })
        
        with patch("builtins.open", unittest.mock.mock_open(read_data=mock_l2r_content)) as mock_file:
            # Need to handle multiple open calls (one for init load BTC, one for process asset)
            # Simulating pipeline logic manually to isolate determinism check
            
            pipeline = Layer3Pipeline()
            # Overlay mock data directly to bypass file open complexity in test
            pipeline.btc_segments = mock_btc_data
            
            # Run 1
            results1 = pipeline.process_asset("TEST_ASSET")
            
            # Run 2
            results2 = pipeline.process_asset("TEST_ASSET")
            
            # Assert Identity
            self.assertEqual(len(results1), 1)
            self.assertEqual(results1[0].ebd_label, EbdLabel.SURVIVOR.value)
            self.assertEqual(json.dumps([r.to_json() for r in results1]), json.dumps([r.to_json() for r in results2]))

if __name__ == '__main__':
    unittest.main()
