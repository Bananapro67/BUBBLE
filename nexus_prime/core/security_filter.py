import re
import json
from typing import Any, Dict, List, Union

def mask_sensitive_data(value: str) -> str:
    """Mask sensitive string values like tokens or passwords."""
    if len(value) > 8:
        return value[:4] + "****" + value[-4:]
    return "****"

def mask_json_response(data: Union[Dict[str, Any], List[Any], str, Any]) -> Any:
    """Recursively mask sensitive keys in JSON responses."""
    sensitive_keys = {"token", "password", "secret", "api_key", "authorization", "access_token"}
    
    if isinstance(data, dict):
        masked_data = {}
        for k, v in data.items():
            if any(sensitive in k.lower() for sensitive in sensitive_keys) and isinstance(v, str):
                masked_data[k] = mask_sensitive_data(v)
            else:
                masked_data[k] = mask_json_response(v)
        return masked_data
    elif isinstance(data, list):
        return [mask_json_response(item) for item in data]
    elif isinstance(data, str):
        # Optional: Add regex-based masking for strings containing JSON or tokens
        # but for simple registry we just return as is if not in a dictionary key.
        return data
    else:
        return data
