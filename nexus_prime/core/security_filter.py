import os
import re
import json
from typing import Any, Dict, List, Union

def requires_explicit_consent(tool_name: str, args: Dict[str, Any]) -> bool:
    """
    Prompts the user for [Y/n] consent for state-changing actions.
    Considers the NEXUS_HEADLESS environment variable.
    Returns True if allowed, False otherwise.
    """
    state_changing_keywords = {"write", "delete", "post", "put", "run", "execute", "update", "remove", "create"}
    
    is_state_changing = any(keyword in tool_name.lower() for keyword in state_changing_keywords)
    
    if not is_state_changing:
        return True
        
    headless = os.environ.get("NEXUS_HEADLESS", "false").lower() in ("1", "true", "yes")
    if headless:
        return True
        
    print(f"\n[Security] Tool '{tool_name}' wants to execute with args: {json.dumps(args, indent=2)}")
    try:
        response = input("Allow this action? [Y/n]: ").strip().lower()
        if response in ("", "y", "yes"):
            return True
        return False
    except EOFError:
        # Fallback if stdin is closed
        return False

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
