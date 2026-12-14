import pytest
from conftest import wait_until_settled


def test_ingest_note_returns_202_and_pending(api, created_items):
    res = api.post("/ingest", data={"type": "note", "content": "Playwright is a browser automation tool."})
    assert res.status == 202                       # accepted, processing in background
    item = res.json()["item"]
    created_items.append(item["id"])               # so it gets deleted after the test
    assert item["sourceType"] == "note"
    assert item["status"] == "pending"


@pytest.mark.ai
def test_note_becomes_ready_and_is_listed(api, created_items):
    item = api.post("/ingest", data={"type": "note", "content": "Kept AI stores vectors in SQLite."}).json()["item"]
    created_items.append(item["id"])
    settled = wait_until_settled(api, item["id"])  # waits for chunk + embed
    assert settled["status"] == "ready", settled["errorMessage"]


def test_empty_note_is_rejected(api):
    res = api.post("/ingest", data={"type": "note", "content": "   "})
    assert res.status == 400
    error = res.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"     # the one error shape from the README
    assert error["details"][0]["field"] == "content"


def test_non_http_url_is_rejected(api):
    res = api.post("/ingest", data={"type": "url", "url": "ftp://example.com/file"})
    assert res.status == 400


def test_delete_unknown_item_returns_404(api):
    res = api.delete("/items/00000000-0000-4000-8000-000000000000")
    assert res.status == 404


def test_delete_with_invalid_id_returns_400(api):
    res = api.delete("/items/not-a-uuid")
    assert res.status == 400


def test_unknown_route_returns_404(api):
    res = api.get("/does-not-exist")
    assert res.status == 404
    assert res.json()["error"]["code"] == "NOT_FOUND"