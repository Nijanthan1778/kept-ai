import os
import time
import pytest
from dotenv import load_dotenv
from playwright.sync_api import Playwright, APIRequestContext

load_dotenv()                                  # reads .env into os.environ
UI_URL = os.getenv("UI_URL")
API_URL = os.getenv("API_URL")


@pytest.fixture(scope="session")
def base_url():
    """pytest-playwright uses this, so page.goto("/") opens UI_URL."""
    return UI_URL


@pytest.fixture
def api(playwright: Playwright) -> APIRequestContext:
    """An HTTP client pointed at the Kept AI server."""
    ctx = playwright.request.new_context(base_url=API_URL)
    yield ctx                                  # the test runs here
    ctx.dispose()                              # cleanup after the test


@pytest.fixture
def created_items(api):
    """Collects item ids a test creates and deletes them afterwards."""
    ids = []
    yield ids
    for item_id in ids:
        api.delete(f"/items/{item_id}")


def wait_until_settled(api, item_id, timeout=60):
    """Ingestion runs in the background: poll GET /items until the item is ready or failed."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        items = api.get("/items").json()["items"]
        item = next((i for i in items if i["id"] == item_id), None)
        if item and item["status"] in ("ready", "failed"):
            return item
        time.sleep(1)
    raise TimeoutError(f"item {item_id} still pending after {timeout}s")