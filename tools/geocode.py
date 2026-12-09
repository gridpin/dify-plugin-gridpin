from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import GridPinError, base_url, first_hit, get, label


class GeocodeTool(Tool):
    """Address to point: one GET /v1/geocode to the configured GridPin server."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        address = str(tool_parameters.get("address") or "").strip()
        if not address:
            raise GridPinError("An address is required")
        base = base_url(self.runtime.credentials.get("server_url"))
        hit = first_hit(get(base, "/v1/geocode", {"q": address, "k": 1}))
        if hit is None:
            yield self.create_text_message(
                f"No address found for {address!r}. GridPin answers only for the countries its server has data for."
            )
            yield self.create_json_message({"found": False, "query": address})
            return
        yield self.create_text_message(label(hit))
        yield self.create_json_message({"found": True, "query": address, **hit})
