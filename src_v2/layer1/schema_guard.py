import os
import json

def get_schema():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    path = os.path.join(root, 'docs', 'governance', 'layer1', 'l1_schema_v1.0.json')
    with open(path, 'r') as f:
        return json.load(f)

def validate_schema(records):
    schema = get_schema()
    fields = schema["fields"]
    expected_order = [f["name"] for f in fields]
    expected_set = set(expected_order)
    
    type_map = {}
    null_map = {}
    for f in fields:
        type_map[f["name"]] = str if f["type"] == "str" else (int if f["type"] == "int" else float)
        null_map[f["name"]] = f["nullable"]
        
    for i, record in enumerate(records):
        keys = list(record.keys())
        keys_set = set(keys)
        
        if keys_set != expected_set:
            if expected_set - keys_set:
                raise ValueError(f"Schema drift: Missing fields {expected_set - keys_set} at index {i}.")
            else:
                raise ValueError(f"Schema drift: Unknown fields {keys_set - expected_set} at index {i}.")
                
        if keys != expected_order:
            raise ValueError(f"Schema drift: Field ordering mismatch at index {i}.")
                
        for k, v in record.items():
            if v is None:
                if not null_map[k]:
                    raise ValueError(f"Null coercion error: Field {k} cannot be null.")
            else:
                expected_type = type_map[k]
                if not isinstance(v, expected_type):
                    raise TypeError(f"Type mismatch for {k}: Expected {expected_type.__name__}, got {type(v).__name__}.")
    
    return True

def convert_binance_array_to_dict(arr) -> dict:
    if len(arr) < 12:
        raise ValueError("Invalid Binance payload, exactly 12 elements expected.")
    
    # Strictly handle types as string or int depending on schema
    return {
        "open_time": int(arr[0]),
        "open": str(arr[1]),
        "high": str(arr[2]),
        "low": str(arr[3]),
        "close": str(arr[4]),
        "volume": str(arr[5]),
        "close_time": int(arr[6]),
        "quote_asset_volume": str(arr[7]),
        "number_of_trades": int(arr[8]),
        "taker_buy_base_asset_volume": str(arr[9]),
        "taker_buy_quote_asset_volume": str(arr[10]),
        "ignore": str(arr[11])
    }
