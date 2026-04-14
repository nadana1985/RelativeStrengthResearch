# Minimal interface to pipeline
import os
import sys

from src_v2.layer1.orchestrator_entry import run_l1_pipeline

def ingest_from_binance(symbol: str):
    # This is a sample interface. The actual API call is separated.
    # The L1 layer rules require strict deterministic arrays mapped to dicts.
    raise NotImplementedError("Ingestion must trigger orchestrator_entry.py via network.")
