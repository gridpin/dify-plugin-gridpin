"""Observers of the GridPin Dify plugin: the client helpers and both tools against a fake GridPin server.

Run from the plugin folder with dify_plugin installed:  python -m pytest -q test
"""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402

from provider.gridpin import GridPinProvider  # noqa: E402
from tools.client import GridPinError, base_url, coordinate, first_hit, label  # noqa: E402
from tools.geocode import GeocodeTool  # noqa: E402
from tools.reverse_geocode import ReverseGeocodeTool  # noqa: E402

HIT = {"lat": 44.8123867, "lon": 20.4609562, "street": "Terazije", "housenumber": "26", "postcode": "",
       "commune": "Stari Grad", "region": "Grad Beograd", "precision": "house", "weak": False, "score": 5.5,
       "flags": ["street_exact"]}


class Fake(BaseHTTPRequestHandler):
    seen: list = []

    def do_GET(self):  # noqa: N802
        url = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        Fake.seen.append((url.path, q))
        if url.path == "/health":
            body = {"status": "ok"}
        elif url.path == "/other/health":
            body = {"status": "starting"}
        elif url.path == "/v1/geocode":
            body = {"results": [HIT] if q.get("q", "").startswith("Terazije") else []}
        elif url.path == "/v1/reverse":
            body = {"results": [HIT] if float(q["lat"]) > 40 else []}
        else:
            self.send_response(404)
            self.end_headers()
            return
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture
def server():
    Fake.seen = []
    httpd = HTTPServer(("127.0.0.1", 0), Fake)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def messages(tool_class, credentials, params):
    out = list(tool_class.from_credentials(credentials).invoke(tool_parameters=params))
    text = [m.message.text for m in out if m.type.value == "text"]
    data = [m.message.json_object for m in out if m.type.value == "json"]
    return text, data


def test_base_url_refuses_what_is_not_http():
    assert base_url("http://gridpin:8080//") == "http://gridpin:8080"
    for bad in ("", None, "gridpin:8080", "ftp://x", "http://x/?a=1", "file:///etc/passwd"):
        with pytest.raises(GridPinError):
            base_url(bad)


def test_coordinates_refuse_none_empty_true_nan_and_out_of_range():
    assert coordinate("44.81", 90) == 44.81
    for bad in (None, "", " ", True, "abc", float("nan"), 91):
        with pytest.raises(GridPinError):
            coordinate(bad, 90)


def test_first_hit_drops_ranking_fields_and_needs_a_point():
    hit = first_hit({"results": [HIT]})
    assert hit["street"] == "Terazije" and "score" not in hit and "flags" not in hit
    assert first_hit({"results": []}) is None
    assert first_hit({"results": [{"street": "x"}]}) is None
    assert "weak match" in label({**HIT, "weak": True})


def test_geocode_returns_text_and_json(server):
    text, data = messages(GeocodeTool, {"server_url": server}, {"address": "Terazije 26, Beograd"})
    assert text == ["Terazije 26, Stari Grad, Grad Beograd: 44.812387, 20.460956 (precision: house)"]
    assert data[0]["found"] is True and data[0]["housenumber"] == "26" and "score" not in data[0]
    assert Fake.seen == [("/v1/geocode", {"q": "Terazije 26, Beograd", "k": "1"})]


def test_geocode_says_not_found_without_guessing(server):
    text, data = messages(GeocodeTool, {"server_url": server}, {"address": "Nowhere 1, Atlantis"})
    assert "No address found" in text[0] and data == [{"found": False, "query": "Nowhere 1, Atlantis"}]


def test_reverse_sends_numbers_and_answers(server):
    text, data = messages(ReverseGeocodeTool, {"server_url": server}, {"latitude": 44.81, "longitude": "20.46"})
    assert data[0]["street"] == "Terazije"
    assert Fake.seen == [("/v1/reverse", {"lat": "44.81", "lon": "20.46", "k": "1"})]
    text, data = messages(ReverseGeocodeTool, {"server_url": server}, {"latitude": 10, "longitude": 10})
    assert data == [{"found": False, "lat": 10.0, "lon": 10.0}]


def test_a_bad_coordinate_is_refused_before_any_request(server):
    with pytest.raises(Exception, match="Not a coordinate"):
        messages(ReverseGeocodeTool, {"server_url": server}, {"latitude": None, "longitude": 1})
    assert Fake.seen == []


def test_a_server_that_is_down_says_how_to_start_it():
    with pytest.raises(Exception, match="not reachable at http://127.0.0.1:9.*gridpin serve"):
        messages(GeocodeTool, {"server_url": "http://127.0.0.1:9"}, {"address": "Terazije 26"})


def test_the_provider_checks_health_and_refuses_another_server(server):
    GridPinProvider()._validate_credentials({"server_url": server})
    with pytest.raises(ToolProviderCredentialValidationError):
        GridPinProvider()._validate_credentials({"server_url": "http://127.0.0.1:9"})
    with pytest.raises(ToolProviderCredentialValidationError):
        GridPinProvider()._validate_credentials({"server_url": "not a url"})
    with pytest.raises(ToolProviderCredentialValidationError, match="did not answer status ok"):
        GridPinProvider()._validate_credentials({"server_url": server + "/other"})
