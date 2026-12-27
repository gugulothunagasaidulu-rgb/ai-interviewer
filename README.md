# AI Interviewer

AI Interviewer is a resume-aware mock interview platform with a Streamlit interview app, FastAPI services, and SQLAlchemy persistence.

## Features

- Candidate details and target-role setup
- Private PDF resume upload and text extraction
- Resume profile analysis with review and correction
- Text interview and optional Beyond Presence video mode
- Groq-powered structured analysis and rubric evaluation
- Deterministic category and overall score calculation
- Final reports, interview history, and text-mode fallback

## Run the Streamlit app locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`. The first run creates `users.db` for account records;
it is ignored by Git. Login and sign-up use bcrypt password hashes. A demo session
uses real Groq and Beyond Presence credits. Demo sessions are limited to
`DEMO_SESSION_LIMIT` per UTC day; change that constant in `auth_store.py` to adjust
the limit.

The AI Interviewer landing page is served at `/` (also `/?page=landing`) from
`landing/index.html`. Its **Go to Dashboard** and **Login** controls switch to the
login screen in Streamlit session state; interview-start links use the existing
`?page=demo` route. Direct `?page=login` and `?page=signup` URLs remain supported.
When rendered by Streamlit, links use `AI_INTERVIEWER_APP_URL` (defaulting to
`http://localhost:8501`). Opening `landing/index.html` directly uses that localhost
origin.

The FastAPI service can still be started separately with
`uvicorn app.main:app --reload`; its API documentation is at `http://127.0.0.1:8000/docs`.

Configure `GROQ_API_KEY` to enable provider-powered resume and interview intelligence. The FastAPI avatar service uses `BEYOND_PRESENCE_API_KEY` and `BEYOND_PRESENCE_AVATAR_ID`. The Streamlit Video Interview uses `BEYOND_PRESENCE_API_KEY`, discovers an available avatar through the Beyond Presence API, and sends only the generated questions and interview instructions to the agent. After the newest conversation for that agent is complete, use **Get interview results** to match the transcript to the questions and evaluate the answers with Groq. Empty, partial, or unmatched transcripts are not scored; you can retry without creating another agent. The application remains usable with deterministic fallbacks when these providers are not configured.

## Tests

```bash
pytest -q
```
