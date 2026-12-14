import pytest
from conftest import wait_until_settled


def test_empty_question_is_rejected(api):
    res = api.post("/query", data={"question": ""})
    assert res.status == 400


def test_unknown_conversation_returns_404(api):
    res = api.post("/query", data={"question": "hello?",
                                   "conversationId": "00000000-0000-4000-8000-000000000000"})
    assert res.status == 404                       # checked before any AI call


@pytest.mark.ai
def test_answer_cites_saved_note(api, created_items):
    note = "The office cafeteria serves masala dosa every Friday."
    item = api.post("/ingest", data={"type": "note", "content": note}).json()["item"]
    created_items.append(item["id"])
    assert wait_until_settled(api, item["id"])["status"] == "ready"

    res = api.post("/query", data={"question": "What does the cafeteria serve on Friday?"})
    assert res.status == 200
    body = res.json()
    assert "dosa" in body["answer"].lower()
    assert any(s["itemId"] == item["id"] and s["cited"] for s in body["sources"])

    # the answer was saved as a conversation
    conv = api.get(f"/conversations/{body['conversationId']}").json()["conversation"]
    assert conv["turns"][0]["question"] == "What does the cafeteria serve on Friday?"
    api.delete(f"/conversations/{body['conversationId']}")   # cleanup