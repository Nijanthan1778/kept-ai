import pytest
from playwright.sync_api import Page, expect
from conftest import wait_until_settled


@pytest.mark.ai
def test_ask_question_shows_cited_answer(page: Page, api, created_items):
    # Arrange: create data through the API (fast), then test the UI
    item = api.post("/ingest", data={"type": "note",
                    "content": "The team offsite is in Ooty on 20 January."}).json()["item"]
    created_items.append(item["id"])
    wait_until_settled(api, item["id"])

    # Act
    page.goto("/")
    page.get_by_placeholder("Ask anything about your saved notes").fill("Where is the team offsite?")
    page.get_by_role("button", name="Ask").click()

    # Assert
    expect(page.get_by_text("Ooty").last).to_be_visible(timeout=30_000)
    page.get_by_role("button", name="Show sources").first.click()
    expect(page.get_by_role("region", name="Sources").first).to_be_visible()


def test_ask_button_disabled_when_empty(page: Page):
    page.goto("/")
    expect(page.get_by_role("button", name="Ask")).to_be_disabled()