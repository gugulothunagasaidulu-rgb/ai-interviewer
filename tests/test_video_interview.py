import streamlit_app
from app.services.beyond_presence_service import BeyondPresenceError


def _video_state(questions):
    return {
        "questions": questions,
        "video_agent_id": None,
        "video_questions_fingerprint": None,
        "video_agent_error": "",
        "video_results_error": "",
        "video_answers": [],
        "interview_mode": None,
        "screen": "mode_selection",
    }


def test_text_interview_still_uses_its_existing_screen(monkeypatch):
    state = _video_state(["Question one"])

    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    monkeypatch.setattr(streamlit_app, "prepare_interview_questions", lambda: True)

    streamlit_app.prepare_text_interview()

    assert state["interview_mode"] == "text"
    assert state["screen"] == "text_interview"


def test_video_agent_is_created_once_per_question_set(monkeypatch):
    questions = ["Question one", "Question two"]
    state = _video_state(questions)
    created_questions = []

    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    monkeypatch.setattr(streamlit_app, "prepare_interview_questions", lambda: True)
    monkeypatch.setattr(streamlit_app, "load_beyond_presence_api_key", lambda: "secret")
    monkeypatch.setattr(
        streamlit_app,
        "create_interview_agent",
        lambda api_key, requested_questions: (
            created_questions.append(list(requested_questions)) or "agent-1"
        ),
    )

    streamlit_app.prepare_video_interview()
    streamlit_app.prepare_video_interview()

    assert created_questions == [questions]
    assert state["video_agent_id"] == "agent-1"
    assert state["screen"] == "video_interview"

    changed_questions = ["Question one updated", "Question two"]
    state["questions"] = changed_questions
    monkeypatch.setattr(
        streamlit_app,
        "create_interview_agent",
        lambda api_key, requested_questions: (
            created_questions.append(list(requested_questions)) or "agent-2"
        ),
    )

    streamlit_app.prepare_video_interview()

    assert created_questions == [questions, changed_questions]
    assert state["video_agent_id"] == "agent-2"
    assert state["video_questions_fingerprint"] == streamlit_app.questions_fingerprint(
        changed_questions
    )


def test_video_agent_api_failure_is_shown_without_losing_the_mode_selection(monkeypatch):
    state = _video_state(["Question one"])

    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    monkeypatch.setattr(streamlit_app, "prepare_interview_questions", lambda: True)
    monkeypatch.setattr(streamlit_app, "load_beyond_presence_api_key", lambda: "secret")

    def fail_to_create_agent(api_key, questions):
        raise BeyondPresenceError("Beyond Presence request failed (HTTP 503).")

    monkeypatch.setattr(streamlit_app, "create_interview_agent", fail_to_create_agent)

    streamlit_app.prepare_video_interview()

    assert state["video_agent_id"] is None
    assert state["video_agent_error"] == (
        "Beyond Presence request failed (HTTP 503)."
    )
    assert state["screen"] == "mode_selection"


def test_new_interview_material_clears_the_cached_video_agent(monkeypatch):
    state = {
        "resume_bytes": b"new resume bytes",
        "resume_fingerprint": "old-resume-fingerprint",
        "resume_text": "old resume text",
        "resume_extraction_status": "Successful",
        "resume_extraction_error": "",
        "questions": ["Old question"],
        "questions_fingerprint": "old-question-fingerprint",
        "video_agent_id": "old-agent",
        "video_questions_fingerprint": "old-video-fingerprint",
        "video_agent_error": "",
        "answers": [],
        "current_question_index": 0,
        "evaluation": None,
        "evaluation_error": "",
        "question_error": "",
        "answer_error": "",
        "end_confirmation": False,
        "restart_confirmation": False,
        "interview_run_id": 0,
        "material_fingerprint": "old-material-fingerprint",
    }

    monkeypatch.setattr(streamlit_app.st, "session_state", state)

    streamlit_app.clear_interview_for_new_material("new-material-fingerprint")

    assert state["video_agent_id"] is None
    assert state["video_questions_fingerprint"] is None


def test_rephrased_questions_and_split_user_messages_map_to_answers(monkeypatch):
    questions = ["Tell me about a project you completed.", "How did you test it?"]
    messages = [
        {"sender": "ai", "message": "Could you describe a project you've completed?"},
        {"sender": "user", "message": "I built a scheduling service."},
        {"sender": "user", "message": "It was used by the support team."},
        {"sender": "ai", "message": "What did you learn from that project?"},
        {"sender": "user", "message": "I learned to validate requirements early."},
        {"sender": "ai", "message": "How did you test the service?"},
        {"sender": "user", "message": "I added unit and integration tests."},
    ]
    calls = []

    def mock_request_groq_json(system_prompt, data, max_tokens):
        calls.append((system_prompt, data, max_tokens))
        return {
            "question_matches": [
                {"question_index": 0, "interviewer_message_index": 0},
                {"question_index": 1, "interviewer_message_index": 5},
            ]
        }

    monkeypatch.setattr(streamlit_app, "request_groq_json", mock_request_groq_json)

    answers, missing = streamlit_app.map_video_transcript_answers(questions, messages)

    assert missing == []
    assert answers == [
        {
            "question_index": 0,
            "question": questions[0],
            "answer": (
                "I built a scheduling service.\n"
                "It was used by the support team.\n"
                "I learned to validate requirements early."
            ),
        },
        {
            "question_index": 1,
            "question": questions[1],
            "answer": "I added unit and integration tests.",
        },
    ]
    assert calls[0][1]["transcript"][0]["text"] == (
        "Could you describe a project you've completed?"
    )
    assert "rephrase a question slightly" in calls[0][0]


def test_partial_video_transcript_reports_missing_question_and_keeps_agent(monkeypatch):
    questions = ["Question one", "Question two"]
    state = _video_state(questions)
    state.update(
        {
            "video_agent_id": "existing-agent",
            "groq_consent": True,
        }
    )
    messages = [
        {"sender": "ai", "message": "Could you ask question one another way?"},
        {"sender": "user", "message": "Answer one"},
    ]
    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    monkeypatch.setattr(streamlit_app, "load_beyond_presence_api_key", lambda: "secret")
    monkeypatch.setattr(
        streamlit_app,
        "get_latest_agent_conversation_messages",
        lambda api_key, agent_id: ("completed", messages),
    )
    monkeypatch.setattr(
        streamlit_app,
        "request_groq_json",
        lambda *args, **kwargs: {
            "question_matches": [
                {"question_index": 0, "interviewer_message_index": 0}
            ]
        },
    )

    streamlit_app.get_video_interview_results()

    assert "covers 1 of 2 questions" in state["video_results_error"]
    assert "Question 2: Question two" in state["video_results_error"]
    assert state["video_agent_id"] == "existing-agent"
    assert state["screen"] == "mode_selection"


def test_empty_transcript_reports_every_question_without_requesting_groq(monkeypatch):
    state = _video_state(["Question one", "Question two"])
    state.update({"video_agent_id": "existing-agent", "groq_consent": True})
    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    monkeypatch.setattr(streamlit_app, "load_beyond_presence_api_key", lambda: "secret")
    monkeypatch.setattr(
        streamlit_app,
        "get_latest_agent_conversation_messages",
        lambda api_key, agent_id: ("completed", []),
    )

    def unexpected_groq_request(*args, **kwargs):
        raise AssertionError("Empty transcripts must not be sent to Groq")

    monkeypatch.setattr(streamlit_app, "request_groq_json", unexpected_groq_request)

    streamlit_app.get_video_interview_results()

    assert "transcript is empty" in state["video_results_error"]
    assert "Question 1: Question one" in state["video_results_error"]
    assert "Question 2: Question two" in state["video_results_error"]
    assert state["video_agent_id"] == "existing-agent"


def test_ongoing_conversation_is_not_evaluated_even_when_all_questions_match(monkeypatch):
    questions = ["Question one"]
    state = _video_state(questions)
    state.update(
        {
            "video_agent_id": "existing-agent",
            "groq_consent": True,
            "interview_mode": "video",
        }
    )
    messages = [
        {"sender": "ai", "message": "Question one"},
        {"sender": "user", "message": "Answer one"},
    ]
    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    monkeypatch.setattr(streamlit_app, "load_beyond_presence_api_key", lambda: "secret")
    monkeypatch.setattr(
        streamlit_app,
        "get_latest_agent_conversation_messages",
        lambda api_key, agent_id: ("ongoing", messages),
    )
    monkeypatch.setattr(
        streamlit_app,
        "request_groq_json",
        lambda *args, **kwargs: {
            "question_matches": [
                {"question_index": 0, "interviewer_message_index": 0}
            ]
        },
    )

    streamlit_app.get_video_interview_results()

    assert "not completed" in state["video_results_error"]
    assert "No questions are missing" in state["video_results_error"]
    assert state["screen"] == "mode_selection"


def test_complete_video_transcript_uses_existing_evaluation_screen(monkeypatch):
    questions = ["Question one"]
    state = _video_state(questions)
    state.update(
        {
            "video_agent_id": "existing-agent",
            "groq_consent": True,
            "interview_mode": "video",
            "target_role": "Engineer",
            "evaluation": None,
            "evaluation_error": "",
        }
    )
    messages = [
        {"sender": "ai", "message": "Question one"},
        {"sender": "user", "message": "Answer one"},
    ]
    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    monkeypatch.setattr(streamlit_app, "load_beyond_presence_api_key", lambda: "secret")
    monkeypatch.setattr(
        streamlit_app,
        "get_latest_agent_conversation_messages",
        lambda api_key, agent_id: ("completed", messages),
    )
    monkeypatch.setattr(
        streamlit_app,
        "request_groq_json",
        lambda *args, **kwargs: {
            "question_matches": [
                {"question_index": 0, "interviewer_message_index": 0}
            ]
        },
    )

    def mock_evaluate():
        assert state["video_answers"][0]["answer"] == "Answer one"
        state["evaluation"] = {"scores": [], "feedback": {}}
        state["evaluation_error"] = ""

    monkeypatch.setattr(streamlit_app, "evaluate_interview", mock_evaluate)

    streamlit_app.get_video_interview_results()

    assert state["screen"] == "interview_complete"
    assert state["video_agent_id"] == "existing-agent"
    assert state["video_results_error"] == ""
