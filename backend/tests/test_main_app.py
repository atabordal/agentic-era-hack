from fastapi.testclient import TestClient
import pytest
import importlib

# Skip if google-adk fast_api glue isn't available
pytest.importorskip("google.adk.cli.fast_api")


def test_fastapi_app_importable_and_has_app():
    module = importlib.import_module("main")
    assert hasattr(module, "app")


def test_root_endpoint_smoke(monkeypatch):
    # The template suggests optional routes; we only test that app can mount.
    module = importlib.import_module("main")
    client = TestClient(module.app)
    # The ADK server may not define '/', so just ensure a 404 or 200 is fine.
    resp = client.get("/")
    assert resp.status_code in {200, 404}
