import re
import time
import pytest
from playwright.sync_api import Page, expect


@pytest.mark.ai
def test_add_note_shows_ready_in_saved_items(page: Page, api):
    note = f"UI test note {int(time.time())}: the parking lot is on level B2."   # unique every run

    page.goto("/")
    page.get_by_role("button", name="Add", exact=True).click()
    page.get_by_role("tab", name="Note").click()
    page.get_by_placeholder("Write or paste a note").fill(note)
    page.get_by_role("button", name="Save note").click()

    page.keyboard.press("Escape")
    page.get_by_role("button", name=re.compile(r"^Saved items")).click()

    # narrow down: the one <li> row that contains our note, then the badge inside it
    row = page.get_by_role("listitem").filter(has_text=note)
    expect(row.get_by_text("Ready", exact=True)).to_be_visible(timeout=60_000)

    # cleanup through the API
    for item in api.get("/items").json()["items"]:
        if item["preview"] and item["preview"].startswith("UI test note"):
            api.delete(f"/items/{item['id']}")


def test_save_button_disabled_when_note_empty(page: Page):
    page.goto("/")
    page.get_by_role("button", name="Add", exact=True).click()
    page.get_by_role("tab", name="Note").click()
    expect(page.get_by_role("button", name="Save note")).to_be_disabled()