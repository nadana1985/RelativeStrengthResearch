import pytest
import numpy as np
from src_v2.layer2_6.core.domain_contract import validate_ohlc_contract
from src_v2.layer2_6.core.transition_matrix import ConstitutionalViolation

def test_l2_6_nan_rejection():
    n = 10
    open_arr = np.full(n, 100.0)
    high_arr = np.full(n, 105.0)
    low_arr = np.full(n, 95.0)
    close_arr = np.full(n, 102.0)
    
    open_arr[5] = np.nan
    
    open_arr.flags.writeable = False
    high_arr.flags.writeable = False
    low_arr.flags.writeable = False
    close_arr.flags.writeable = False
    
    with pytest.raises(ConstitutionalViolation, match="Non-finite values detected: open contains NaN"):
        validate_ohlc_contract(open_arr, high_arr, low_arr, close_arr)
