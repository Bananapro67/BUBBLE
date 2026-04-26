import os
import yaml
import requests
import logging
from typing import Any, Dict, Optional
from nexus_prime.core.auth_vault import AuthVault
from nexus_prime.tools.base import BaseTool, registry

logger = logging.getLogger(__name__)

class UnifiedAdapterError(Exception):
    pass

class UnifiedAdapterTool(BaseTool):
    """
    Unified Tool Adapter for HTTP requests.
    """
    def __init__(self, name: str, app_config: Dict[str, Any]):
        self.name = f"adapter_{name}"
        self.app_config = app_config
        self.description = app_config.get("description", f"Unified adapter for {name}")
        self.auth_vault = AuthVault()
        
    def execute(self, method: str, endpoint: str, data: Optional[Dict[str, Any]] = None, **kwargs) -> Any:
        base_url = self.app_config.get("base_url", "")
        url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        
        method = method.upper()
        # Security Enforcement: Explicit Consent check for POST/PUT/DELETE requests
        if method in ["POST", "PUT", "DELETE", "PATCH"]:
            from nexus_prime.core.security_filter import requires_explicit_consent
            if not requires_explicit_consent(f"unified_adapter.{method}", {"url": url, "data": data}):
                raise UnifiedAdapterError(f"Execution aborted by user or security policy: {method} {url}")

        headers = kwargs.get("headers", {})
        
        # Token injection from AuthVault
        service_name = self.app_config.get("auth_service_name", self.name)
        token = self.auth_vault.retrieve(service_name)
        
        if token:
            auth_type = self.app_config.get("auth_type", "Bearer")
            headers["Authorization"] = f"{auth_type} {token}".strip()
            
        try:
            response = requests.request(
                method=method,
                url=url,
                json=data,
                headers=headers,
                timeout=self.app_config.get("timeout", 30)
            )
            response.raise_for_status()
            try:
                return response.json()
            except ValueError:
                return response.text
        except Exception as e:
            logger.error(f"Request failed: {e}")
            raise UnifiedAdapterError(f"Request to {url} failed: {e}") from e

def load_unified_adapters(config_path: str = "config.yaml"):
    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return

    apps = config.get("apps", {})
    if isinstance(apps, list):
        apps = {app_name: {} for app_name in apps if isinstance(app_name, str) and app_name != "Skip for now"}

    for app_name, app_config in apps.items():
        try:
            tool = UnifiedAdapterTool(app_name, app_config)
            if tool.name not in registry._tools:
                registry.register(tool)
        except Exception as e:
            logger.error(f"Failed to register adapter {app_name}: {e}")
