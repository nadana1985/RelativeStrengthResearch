import pytest
import numpy as np
from src_v2.layer2_6.core.domain_contract import validate_ohlc_contract
from src_v2.layer2_6.core.transition_matrix import ConstitutionalViolation

def test_l2_6_dtype_rejection():
    n = 10
    open_arr = np.full(n, 100.0, dtype=np.float32) # Invalid dtype
    high_arr = np.full(n, 105.0)
    low_arr = np.full(n, 95.0)
    close_arr = np.full(n, 102.0)
    
    open_arr.flags.writeable = False
    high_arr.flags.writeable = False
    low_arr.flags.writeable = False
    close_arr.flags.writeable = False
    
    with pytest.raises(ConstitutionalViolation, match="Invalid dtype"):
        validate_ohlc_contract(open_arr, high_arr, low_arr, close_arr)

def test_l2_6_subclass_rejection():
    import pandas as pd
    n = 10
    open_arr = pd.Series(np.full(n, 100.0)).values # is an ndarray but fine.
    
    # We must explicitly test subclass rejection
    class MaliciousArray(np.ndarray):
        pass
        
    bad_arr = np.full(n, 100.0).view(MaliciousArray)
    high_arr = np.full(n, 105.0)
    low_arr = np.full(n, 95.0)
    close_arr = np.full(n, 102.0)
    
    bad_arr.flags.writeable = False
    high_arr.flags.writeable = False
    low_arr.flags.writeable = False
    close_arr.flags.writeable = False
    
    with pytest.raises(ConstitutionalViolation, match="Invalid memory layout: open is a subclassed array"):
        validate_ohlc_contract(bad_arr, high_arr, low_arr, close_arr)
