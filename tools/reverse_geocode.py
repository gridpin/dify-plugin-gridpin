from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import base_url, coordinate, first_hit, get, label


class ReverseGeocodeTool(Tool):
    """Point to address: one GET /v1/reverse to the configured GridPin server."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        lat = coordinate(tool_parameters.get("latitude"), 90)
        lon = coordinate(tool_parameters.get("longitude"), 180)
        base = base_url(self.runtime.credentials.get("server_url"))
        hit = first_hit(get(base, "/v1/reverse", {"lat": lat, "lon": lon, "k": 1}))
        if hit is None:
            yield self.create_text_message(
                f"No address near {lat}, {lon}. GridPin answers only for the countries its server has data for."
            )
            yield self.create_json_message({"found": False, "lat": lat, "lon": lon})
            return
        yield self.create_text_message(label(hit))
        yield self.create_json_message({"found": True, **hit})
