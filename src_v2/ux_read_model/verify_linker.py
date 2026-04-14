import os
import sys
import json
import logging

# Add project root to sys.path to import the linker
project_root = "f:/RelativeStrengthResearch"
sys.path.append(project_root)

from src_v2.ux_read_model.linker import RSStructureLinker, ResolutionError, GovernanceViolationError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VERIFY_LINKER")

def run_verification(symbol="RIFUSDT"):
    logger.info(f"Starting verification for {symbol}")
    
    linker = RSStructureLinker(project_root)
    
    try:
        # Test Case 1: Resolve Layer 2
        l2_path = linker.resolve_symbol_artifact("RS_L2", symbol)
        logger.info(f"Resolved L2 for {symbol}: {l2_path}")
        
        # Test Case 2: Resolve Layer 2.6 Daily
        l26_path = linker.resolve_symbol_artifact("STRUCTURAL_L2_DAILY", symbol)
        logger.info(f"Resolved L2.6 for {symbol}: {l26_path}")
        
        # Test Case 3: Get Aligned Data
        # We need the actual hashes from the registry to simulate a valid request
        registry = linker.registry
        l2_hash = registry["artifact_hash_map"]["RS_L2"]
        l26_hash = registry["artifact_hash_map"]["STRUCTURAL_L2_DAILY"]
        
        logger.info(f"Fetching aligned data with hashes: L2={l2_hash[:8]}, L2.6={l26_hash[:8]}")
        data = linker.get_aligned_data(symbol, start_ts=None, end_ts=None, l2_hash=l2_hash, l26_hash=l26_hash)
        
        logger.info(f"Success! Data count: {data['meta']['count']}")
        logger.info(f"Current structural state: {data['meta']['current_state']}")
        
        # Print first few data points
        logger.info(f"Sample data: {data['data'][:2]}")
        
    except (ResolutionError, GovernanceViolationError) as e:
        logger.error(f"FAILURE: {str(e)}")
    except Exception as e:
        logger.exception(f"Unexpected error: {str(e)}")

if __name__ == "__main__":
    target_symbol = sys.argv[1] if len(sys.argv) > 1 else "RIFUSDT"
    run_verification(target_symbol)
