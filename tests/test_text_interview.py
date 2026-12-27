import streamlit_app


def _text_interview_state():
    return {
        "questions": ["Question one", "Question two"],
        "answers": [],
        "current_question_index": 0,
        "answer_error": "",
        "text_chat_timestamps": {},
    }


def test_text_answer_is_saved_once_and_advances_to_the_next_question(monkeypatch):
    state = _text_interview_state()
    monkeypatch.setattr(streamlit_app.st, "session_state", state)

    error = streamlit_app.save_text_answer(0, "  A concise answer.  ")

    assert error is None
    assert state["answers"] == [
        {
            "question_index": 0,
            "question": "Question one",
            "answer": "A concise answer.",
        }
    ]
    assert state["current_question_index"] == 1
    assert state["text_chat_timestamps"]["answer:0"]


def test_empty_text_answer_is_rejected_without_advancing(monkeypatch):
    state = _text_interview_state()
    monkeypatch.setattr(streamlit_app.st, "session_state", state)

    error = streamlit_app.save_text_answer(0, "   ")

    assert error == "Please enter an answer before sending."
    assert state["answers"] == []
    assert state["current_question_index"] == 0


def test_duplicate_text_answer_keeps_the_saved_answer(monkeypatch):
    state = _text_interview_state()
    monkeypatch.setattr(streamlit_app.st, "session_state", state)
    streamlit_app.save_text_answer(0, "First answer")

    error = streamlit_app.save_text_answer(0, "Duplicate answer")

    assert error == "This question was already answered. Your saved answer was kept."
    assert state["answers"][0]["answer"] == "First answer"
    assert state["current_question_index"] == 1
