from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.client import GridPinError, base_url, get


class GridPinProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """The server answers /health with status ok; anything else keeps the settings from being saved."""
        try:
            base = base_url(credentials.get("server_url"))
            health = get(base, "/health", {})
        except GridPinError as error:
            raise ToolProviderCredentialValidationError(str(error)) from None
        if not isinstance(health, dict) or health.get("status") != "ok":
            raise ToolProviderCredentialValidationError(f"{base}/health did not answer status ok: is this a GridPin server?")
