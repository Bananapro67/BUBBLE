import os
import questionary
from typing import Any, Dict, List
import httpx
from .base import BaseTool, register_tool

@register_tool
class TelephonyOpsTool(BaseTool):
    name = "telephony_ops"
    description = "Diagnostic capabilities to search, buy, and interact with Twilio numbers or trigger AI calls via Bland/Vapi."

    def execute(self, action: str, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Execute a Telephony operation.

        Args:
            action (str): Action to perform ('search_numbers', 'buy_number', 'trigger_call').
            **kwargs: Arguments specific to the action.

        Returns:
            Any: The result of the operation.
        """
        if not isinstance(action, str) or not action.strip():
            raise ValueError("The 'action' parameter must be a non-empty string.")

        twilio_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
        twilio_token = os.getenv("TWILIO_AUTH_TOKEN", "")
        bland_api_key = os.getenv("BLAND_API_KEY", "")

        if action in ["search_numbers", "buy_number"]:
            if not twilio_sid or not twilio_token:
                raise ValueError("TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN environment variables must be set for Twilio ops.")

        if action == "trigger_call":
            if not bland_api_key:
                raise ValueError("BLAND_API_KEY environment variable must be set for triggering AI calls via Bland.")

        state_modifying_actions = ["buy_number", "trigger_call"]
        
        if action in state_modifying_actions:
            from nexus_prime.core.security_filter import requires_explicit_consent
            if not requires_explicit_consent("telephony_ops", {"action": action, **kwargs}):
                return {"status": "Execution aborted by user or security policy."}

        if action == "search_numbers":
            country_code = kwargs.get("country_code", "US")
            area_code = kwargs.get("area_code", "")
            
            # Use httpx for Twilio REST API to avoid heavy twilio python package dependency
            url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/AvailablePhoneNumbers/{country_code}/Local.json"
            params = {}
            if area_code:
                params["AreaCode"] = area_code
                
            try:
                response = httpx.get(
                    url,
                    auth=(twilio_sid, twilio_token),
                    params=params,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()
                return {
                    "available_phone_numbers": [
                        {
                            "phone_number": number["phone_number"],
                            "locality": number.get("locality"),
                            "region": number.get("region")
                        }
                        for number in data.get("available_phone_numbers", [])
                    ][:10]
                }
            except Exception as e:
                raise RuntimeError(f"Twilio API error: {e}")

        elif action == "buy_number":
            phone_number = kwargs.get("phone_number")
            if not phone_number:
                raise ValueError("The 'phone_number' parameter is required for 'buy_number'.")
                
            url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/IncomingPhoneNumbers.json"
            data = {"PhoneNumber": phone_number}
            
            try:
                response = httpx.post(
                    url,
                    auth=(twilio_sid, twilio_token),
                    data=data,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                raise RuntimeError(f"Twilio API error: {e}")

        elif action == "trigger_call":
            phone_number = kwargs.get("phone_number")
            task = kwargs.get("task")
            if not phone_number or not task:
                raise ValueError("Parameters 'phone_number' and 'task' are required for 'trigger_call'.")
                
            # Example using Bland AI API
            url = "https://api.bland.ai/v1/calls"
            headers = {"authorization": bland_api_key}
            data = {
                "phone_number": phone_number,
                "task": task,
                "voice": kwargs.get("voice", "nat"),
                "record": kwargs.get("record", True)
            }
            
            try:
                response = httpx.post(
                    url,
                    json=data,
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                raise RuntimeError(f"Bland AI API error: {e}")

        else:
            raise ValueError(f"Unsupported action: '{action}'")
