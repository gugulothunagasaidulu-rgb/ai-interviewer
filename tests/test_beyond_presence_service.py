import httpx
import pytest

from app.services.beyond_presence_service import (
    BeyondPresenceError,
    create_interview_agent,
    get_latest_agent_conversation_messages,
)


API_KEY = "test-beyond-presence-key"
QUESTIONS = [
    "Tell me about a project you completed.",
    "How do you diagnose a production issue?",
]


def test_create_agent_paginates_avatars_and_sends_only_interview_content(monkeypatch):
    responses = [
        httpx.Response(
            200,
            json={"data": [], "has_more": True, "next_cursor": "next-page"},
        ),
        httpx.Response(
            200,
            json={
                "data": [
                    {"id": "training-avatar", "status": "training"},
                    {"id": "available-avatar", "status": "available"},
                ],
                "has_more": False,
            },
        ),
        httpx.Response(201, json={"id": "agent-123"}),
    ]
    calls = []

    def mock_request(method, url, **kwargs):
        calls.append((method, url, kwargs))
        return responses.pop(0)

    monkeypatch.setattr("app.services.beyond_presence_service.httpx.request", mock_request)

    agent_id = create_interview_agent(API_KEY, QUESTIONS)

    assert agent_id == "agent-123"
    assert len(calls) == 3
    for _, _, kwargs in calls:
        assert kwargs["headers"] == {"x-api-key": API_KEY}
        assert kwargs["timeout"] == 15.0
    assert calls[1][2]["params"]["cursor"] == "next-page"

    payload = calls[2][2]["json"]
    assert payload["avatar_id"] == "available-avatar"
    assert payload["max_session_length_minutes"] == 15
    assert payload["greeting"].endswith(QUESTIONS[0])
    assert all(question in payload["system_prompt"] for question in QUESTIONS)
    assert "one question per turn" in payload["system_prompt"]
    assert "resume" not in str(payload).lower()


def test_api_error_is_clear_and_does_not_expose_api_key(monkeypatch):
    def mock_request(method, url, **kwargs):
        return httpx.Response(401, json={"detail": f"Rejected key {API_KEY}"})

    monkeypatch.setattr("app.services.beyond_presence_service.httpx.request", mock_request)

    with pytest.raises(BeyondPresenceError) as error:
        create_interview_agent(API_KEY, QUESTIONS)

    assert "HTTP 401" in str(error.value)
    assert "Rejected key [redacted]" in str(error.value)
    assert API_KEY not in str(error.value)


def test_conversation_search_paginates_and_fetches_matching_agent_transcript(monkeypatch):
    calls = []
    responses = [
        httpx.Response(
            200,
            json={
                "data": [
                    {"id": "other-agent-session", "agent_id": "other-agent", "status": {"type": "completed"}},
                    {"id": "latest-session", "agent_id": "agent-123", "status": {"type": "ongoing"}},
                ],
                "has_more": True,
                "next_cursor": "older-page",
            },
        ),
        httpx.Response(
            200,
            json={
                "data": [
                    {"id": "old-session", "agent_id": "agent-123", "status": {"type": "completed"}},
                ],
                "has_more": False,
            },
        ),
        httpx.Response(
            200,
            json=[
                {"sender": "ai", "message": "Question one", "sent_at": "2026-01-01T00:00:00Z"},
                {"sender": "user", "message": "Answer", "sent_at": "2026-01-01T00:00:10Z"},
            ],
        ),
    ]

    def mock_request(method, url, **kwargs):
        calls.append((method, url, kwargs))
        return responses.pop(0)

    monkeypatch.setattr("app.services.beyond_presence_service.httpx.request", mock_request)

    status, messages = get_latest_agent_conversation_messages(API_KEY, "agent-123")

    assert status == "ongoing"
    assert messages[1]["message"] == "Answer"
    assert len(calls) == 3
    assert calls[0][2]["params"] == {"limit": 50}
    assert calls[1][2]["params"] == {"limit": 50, "cursor": "older-page"}
    assert calls[2][1].endswith("/conversations/latest-session/messages")
    assert all(call[2]["headers"] == {"x-api-key": API_KEY} for call in calls)
    assert all(call[2]["timeout"] == 15.0 for call in calls)


def test_no_matching_agent_conversation_has_clear_error(monkeypatch):
    responses = [
        httpx.Response(
            200,
            json={
                "data": [{"id": "different", "agent_id": "other", "status": {"type": "completed"}}],
                "has_more": False,
            },
        )
    ]
    monkeypatch.setattr(
        "app.services.beyond_presence_service.httpx.request",
        lambda *args, **kwargs: responses.pop(0),
    )

    with pytest.raises(BeyondPresenceError, match="No video interview conversation"):
        get_latest_agent_conversation_messages(API_KEY, "agent-123")
