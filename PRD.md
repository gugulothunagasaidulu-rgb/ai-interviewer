# Product Requirements Document (PRD)
## AI Interviewer — Resume-Aware Mock Interview Platform

| Document field | Details |
|---|---|
| Product name | AI Interviewer |
| Document type | Product Requirements Document |
| Version | 1.0 |
| Status | Proposed — ready for implementation planning |
| Project type | Final-year academic project / MVP |
| Primary language | Python (backend and AI orchestration) |
| LLM provider | Groq API |
| Video avatar provider | Beyond Presence |
| Primary interface | Web application |
| Intended users | Students, fresh graduates, and job seekers |

---

## 1. Product overview

AI Interviewer is a web-based mock-interview application that allows a candidate to practise for a specific job role using their own resume as context. The candidate enters their name and target role, uploads a PDF resume, and chooses either a text-based interview or a video interview with an AI avatar.

The system extracts relevant information from the resume, creates a role-appropriate interview plan, asks questions one at a time, evaluates the candidate's answers against a transparent rubric, and generates a final report with scores and improvement suggestions.

Groq provides the language-model inference used for resume understanding, question generation, conversational follow-ups, and answer evaluation. Beyond Presence provides the visual avatar experience for the video-interview mode. The application backend, session management, scoring logic, and data handling are implemented in Python.

### 1.1 Product vision

Make realistic, accessible interview practice available to students and early-career candidates, with feedback that is specific to both the target role and the candidate's resume.

### 1.2 Problem statement

Candidates often practise with generic question lists or chatbots that do not understand their resume or target role. They may receive vague feedback and have no consistent way to identify strengths, weak areas, or progress.

AI Interviewer addresses this by combining:
- Resume-aware interview preparation.
- Role-specific questions.
- A conversational interview experience.
- Consistent, rubric-based evaluation.
- A final report with actionable feedback.

### 1.3 Product principles

1. **Practice, not prediction:** Scores are practice feedback, not a prediction of hiring success.
2. **Grounded questions:** Resume-specific questions should be based on information actually extracted from the uploaded document.
3. **Consistent evaluation:** Answers should be judged using a defined rubric rather than an unexplained LLM score.
4. **Candidate control:** The candidate chooses text or video mode and can end the session.
5. **Privacy by design:** Collect only the information required to run the interview and clearly explain retention.
6. **Graceful degradation:** Text mode must remain usable if the avatar service is unavailable.

---

## 2. Goals and non-goals

### 2.1 Goals

The MVP must allow a candidate to:

- Enter their name and target job role.
- Upload a PDF resume.
- Receive a structured summary of the resume.
- Review or confirm the extracted skills and experience before starting.
- Choose text interview or video interview.
- Complete a multi-question interview with relevant follow-up questions.
- Receive question-level feedback and an overall score.
- View a final performance report with strengths, improvement areas, and suggested next steps.

The system must also:

- Use Groq through a server-side API integration.
- Integrate Beyond Presence for the video avatar experience, subject to account access, plan limits, and API availability.
- Expose documented REST API endpoints.
- Store interview sessions and results safely.
- Handle invalid files, API failures, timeouts, and interrupted sessions.

### 2.2 Non-goals for the MVP

The first release will not:

- Predict whether a company will hire the candidate.
- Make real recruitment or rejection decisions.
- Verify the truth of resume claims.
- Provide facial-expression, emotion, personality, honesty, or confidence detection.
- Rank candidates against other people.
- Support live interviews with human recruiters.
- Generate a professionally certified assessment.
- Support every file type; PDF is the only resume format in the MVP.
- Guarantee that every interview is identical; questions may vary while following the same interview plan and rubric.

---

## 3. Target users and primary use cases

### 3.1 Primary persona

**Student / fresher**
- Has a resume and is applying for internships or entry-level jobs.
- Wants to practise technical and HR questions.
- Needs feedback in simple, actionable language.
- May prefer text mode because of limited bandwidth, privacy, or lack of a microphone/camera.

### 3.2 Secondary persona

**Early-career job seeker**
- Has some project or work experience.
- Wants questions based on their resume and a particular job description or role.
- Wants to identify gaps before an actual interview.

### 3.3 Main use cases

1. Practise for a Java Developer interview using a resume.
2. Practise for a Python Developer interview with project-specific questions.
3. Practise HR and behavioural questions.
4. Practise explaining projects and technologies listed in a resume.
5. Review performance after an interview and identify topics to revise.

---

## 4. Scope and release priorities

| Feature | MVP priority | Description |
|---|---:|---|
| Candidate details | P0 | Collect candidate name and target role |
| PDF upload and validation | P0 | Accept and validate a PDF resume |
| Resume text extraction | P0 | Extract text from a text-based PDF |
| Resume analysis | P0 | Extract skills, projects, education, and experience |
| Interview mode selection | P0 | Let candidate select text or video |
| Text interview | P0 | Complete a multi-turn interview |
| Question generation | P0 | Generate role- and resume-relevant questions |
| Answer evaluation | P0 | Evaluate each answer using a rubric |
| Final report | P0 | Show overall score, category scores, and feedback |
| Session persistence | P0 | Save progress and final results |
| Video avatar integration | P1 | Connect Beyond Presence to the interview agent |
| Voice input / speech-to-text | P1 | Capture spoken candidate answers |
| Text-to-speech | P1 | Speak interviewer questions |
| Interview history | P1 | List previous completed interviews |
| Downloadable report | P2 | Export report as PDF |
| Job-description input | P2 | Tailor questions to a pasted job description |
| Progress dashboard | P2 | Compare practice sessions over time |

**Recommended delivery strategy:** Complete the P0 text-interview workflow first. Add the Beyond Presence video experience after the question, answer, and scoring pipeline works reliably. This reduces the risk of the external real-time video integration blocking the entire project.

---

## 5. User journey and functional requirements

### 5.1 End-to-end user journey

1. Candidate opens the application.
2. Candidate enters their name.
3. Candidate enters the job role they are applying for.
4. Candidate uploads a PDF resume.
5. Backend validates the file and extracts its text.
6. AI analyses the resume and produces a structured candidate profile.
7. Application displays the extracted profile for confirmation.
8. Candidate selects Text Interview or Video Interview.
9. System creates an interview plan and starts the session.
10. AI interviewer asks one question at a time.
11. Candidate submits a typed answer or responds through the video/voice interface.
12. System stores the answer and evaluates it.
13. Interview continues until the planned questions are complete or the candidate ends it.
14. System calculates the final score and creates a report.
15. Candidate views the report and can optionally download it.

### 5.2 Candidate details

**FR-01 — Name**
- The application shall provide a required name field.
- The name shall be trimmed and validated.
- The application shall not require a legal name; a display name is sufficient.

**FR-02 — Target role**
- The application shall provide a required target-role field.
- Examples: Python Developer, Java Developer, Frontend Developer, Data Analyst.
- The role shall be included in the resume analysis and interview-generation context.

**Acceptance criteria**
- The candidate cannot proceed without a non-empty name and role.
- Validation errors shall be shown next to the relevant field.
- The candidate can correct the values before the interview begins.

### 5.3 Resume upload and processing

**FR-03 — PDF upload**
- The application shall accept PDF files only in the MVP.
- The backend shall validate file extension, MIME type, file signature, and file size.
- Suggested initial file-size limit: 5 MB, configurable by the administrator.
- The backend shall reject empty, malformed, encrypted/unreadable, or unsupported files with a clear message.
- The original file shall not be exposed through a public URL.

**FR-04 — Text extraction**
- The backend shall extract text from text-based PDFs using a Python PDF-processing library such as PyMuPDF.
- The backend shall detect when the PDF contains little or no extractable text.
- For scanned/image-only PDFs, the MVP shall show a message that OCR is not supported yet, rather than silently producing an inaccurate profile.
- OCR can be considered for a later release.

**FR-05 — Resume analysis**
The LLM shall convert extracted resume text into structured data, including:
- Candidate name, if present in the resume.
- Education.
- Skills and technologies.
- Projects and project descriptions.
- Internships and work experience.
- Certifications, if present.
- Notable achievements, if present.
- Potential topics to explore during the interview.

The system shall distinguish between information explicitly found in the resume and information that is missing or unclear. It must not invent experience, qualifications, or skills.

**FR-06 — Candidate review**
- The application shall show a concise resume summary and extracted skills.
- The candidate shall be able to confirm the profile before interview generation.
- The candidate should be able to correct obvious extraction errors or proceed with the extracted profile.
- The raw resume text should not be displayed by default.

**Acceptance criteria**
- A valid text-based PDF can be uploaded and analysed.
- Invalid files are rejected before LLM processing.
- The resume analysis is returned in a defined JSON structure.
- Missing information is represented as unknown/empty, not fabricated.
- The candidate can proceed after reviewing the summary.

### 5.4 Interview setup

**FR-07 — Mode selection**
The application shall offer:
- **Text interview:** Candidate types answers in a chat interface.
- **Video interview:** Candidate interacts with a Beyond Presence avatar, with voice input/output and real-time avatar video where supported by the configured integration.

Before video mode begins, the application shall:
- Explain that microphone and camera permissions may be required.
- Request browser permissions only when needed.
- Provide a device check or connection test.
- Offer a way to return to text mode if setup fails.

**FR-08 — Interview configuration**
For the MVP, use a configurable default interview plan:
- 2 resume/project questions.
- 3 role-specific technical questions.
- 2 problem-solving or scenario questions.
- 2 behavioural/HR questions.

Default total: 9 questions. This value must be configurable in backend settings.

The interview may include a limited number of follow-up questions when an answer is unclear or needs deeper exploration. Follow-ups must count toward a configurable maximum so the session does not continue indefinitely.

### 5.5 Interview conversation

**FR-09 — One question at a time**
- The interviewer shall ask one primary question at a time.
- The candidate shall submit an answer before the next primary question is shown.
- The UI shall show progress, such as Question 3 of 9.
- The candidate shall be able to end the interview.
- The system shall preserve submitted answers if the page is refreshed or the network briefly disconnects.

**FR-10 — Conversational behaviour**
The AI interviewer shall:
- Introduce itself and explain the interview format.
- Use a professional, neutral, encouraging tone.
- Ask questions appropriate to the selected role and resume.
- Ask follow-up questions only when useful.
- Avoid giving the ideal answer during the interview.
- Avoid unrelated conversation.
- Avoid asking for sensitive personal information.
- Never claim that it is a real human recruiter.

**FR-11 — Text mode**
- Display interviewer messages and candidate messages in a chat layout.
- Provide a multi-line answer field and submit action.
- Disable duplicate submission while a request is processing.
- Display a retry action if the request fails.
- Preserve the last submitted answer and session state.

**FR-12 — Video mode**
- Display the Beyond Presence avatar in the interview area.
- Deliver interviewer speech through the configured audio/agent pipeline.
- Capture candidate speech through the browser and configured speech-to-text component.
- Send the transcribed answer to the same interview orchestration and evaluation pipeline used by text mode.
- Show a transcript or a clear indication of what the system heard, where practical.
- Provide mute, end-interview, and text-mode fallback controls.

**Important integration boundary:** Beyond Presence is the avatar/video layer, not automatically the entire interview brain. The proposed architecture keeps Groq and the Python interview orchestrator responsible for interview logic. The exact Beyond Presence integration path (Speech-to-Video with a custom voice agent, or Managed Agents with an external/custom LLM connection) must be validated against the current account, SDK, and API documentation before implementation.

### 5.6 Answer evaluation

**FR-13 — Per-answer evaluation**
Each submitted answer shall be evaluated using a structured rubric. Suggested dimensions:

| Dimension | Weight | What is evaluated |
|---|---:|---|
| Relevance | 30% | Does the answer address the question? |
| Technical accuracy | 30% | Are concepts and facts correct? |
| Clarity and structure | 20% | Is the answer understandable and logically organised? |
| Depth / examples | 20% | Does the candidate explain reasoning or provide a relevant example? |

Weights shall be configurable and sum to 100%.

For behavioural questions, the evaluator may use a behavioural rubric (context, action, result, reflection) instead of technical accuracy. The report must identify which rubric was used.

Each answer evaluation should return:
- Score from 0 to 100.
- Dimension-level scores.
- What the candidate did well.
- What was missing or incorrect.
- A concise improvement suggestion.
- Optional relevant topics to revise.

**FR-14 — Evaluation safeguards**
- The LLM shall be instructed to evaluate only the submitted answer and relevant question/context.
- The system shall not award points for skills merely listed in the resume if the answer does not demonstrate them.
- The evaluator shall accept equivalent correct explanations and reasonable alternative approaches.
- The evaluator shall not penalise grammar or accent unless communication clarity is materially affected.
- The system shall not infer personality, intelligence, honesty, emotion, or employability from appearance, voice, or facial movements.
- If the answer is too short or unclear to evaluate, the system may ask one clarification question or mark the evaluation as insufficient evidence.

### 5.7 Final score and report

**FR-15 — Final report**
At the end of the interview, the application shall generate a report containing:

1. Candidate name and target role.
2. Interview date and mode.
3. Number of questions answered.
4. Overall practice score.
5. Category scores.
6. Question-by-question feedback.
7. Strengths demonstrated.
8. Areas to improve.
9. Suggested topics to revise.
10. Suggested practice actions.

**Proposed score categories**
- Resume and project explanation.
- Role-specific technical knowledge.
- Problem-solving and reasoning.
- Communication and answer structure.
- Behavioural responses.

The overall score should be calculated from the stored evaluation results using deterministic backend code. The LLM may provide the explanations, but it should not be allowed to arbitrarily change the arithmetic.

**Suggested interpretation bands**
- 85–100: Strong practice performance.
- 70–84: Good foundation; refine weaker areas.
- 50–69: Developing; more practice recommended.
- 0–49: Needs focused preparation.

These bands are coaching labels for this application only. They are not industry standards or hiring thresholds.

**FR-16 — Incomplete interview**
- If the candidate ends early, the report shall clearly say “Incomplete interview”.
- The system shall calculate scores only from answers that were actually submitted and evaluated.
- The report shall show how many questions were completed.
- It shall not treat unanswered questions as incorrect answers without clearly explaining the policy.

---

## 6. AI and LLM requirements

### 6.1 Groq integration

Groq shall be used through its official API and Python SDK where appropriate.

Responsibilities:
- Resume profile extraction from extracted PDF text.
- Interview-plan generation.
- Primary question generation.
- Follow-up question generation.
- Answer evaluation.
- Final qualitative feedback generation.

The model name shall be configured through environment variables rather than hard-coded throughout the application. The team shall select a currently available model after testing its quality, context window, latency, structured-output support, and free-tier limits.

**Important:** Groq's free access is subject to model-specific rate limits and usage policies. Do not design the application on the assumption of unlimited free requests. Add retry handling, request limits, concise prompts, and a clear user-facing error when the configured quota is exhausted. Check the current [Groq rate limits](https://console.groq.com/docs/rate-limits), [text generation documentation](https://console.groq.com/docs/text-chat), and [API reference](https://console.groq.com/docs/api-reference) during implementation.

### 6.2 Prompt design

Maintain separate, versioned prompts for:
- Resume analysis.
- Interview plan generation.
- Question generation.
- Follow-up generation.
- Technical answer evaluation.
- Behavioural answer evaluation.
- Final report narrative.

Prompts should define:
- The model's role.
- Candidate and target-role context.
- Relevant resume evidence.
- Expected output schema.
- Evaluation rubric.
- Prohibited assumptions.
- Maximum response length.
- Instructions to return valid structured output.

Do not use one enormous prompt for the whole application. Separate tasks make debugging, testing, and prompt improvements easier.

### 6.3 Structured output

Where supported by the selected model/API, request JSON output and validate it with Pydantic models. If output is malformed:
1. Attempt a limited repair/retry.
2. Validate again.
3. If still invalid, return a controlled error and log the failure without exposing secrets or raw sensitive content.

Example resume profile:

```json
{
  "skills": ["Python", "SQL", "FastAPI"],
  "education": [
    {
      "qualification": "B.Tech",
      "field": "Electronics and Communication Engineering",
      "institution": "Example Institute"
    }
  ],
  "projects": [
    {
      "name": "Example Project",
      "description": "Short extracted description",
      "technologies": ["Python", "API"]
    }
  ],
  "experience": [],
  "certifications": [],
  "unclear_items": []
}
```

Example answer evaluation:

```json
{
  "score": 78,
  "rubric": {
    "relevance": 85,
    "technical_accuracy": 75,
    "clarity": 80,
    "depth": 70
  },
  "strengths": ["Explained the main concept correctly."],
  "improvements": ["Add a practical example."],
  "topics_to_revise": ["API error handling"]
}
```

The application must validate score ranges and required fields before saving the result.

### 6.4 Interview context management

For every LLM request, provide only the context needed for that task:
- Target role.
- Relevant resume profile fields.
- Interview plan.
- Current question.
- Recent conversation turns, where needed.

Avoid sending the entire resume and full interview history with every request if a smaller relevant context is sufficient. This reduces token use and helps stay within rate limits.

---

## 7. Beyond Presence video-avatar requirements

### 7.1 Purpose

Beyond Presence shall provide the visual avatar experience for video interviews. The AI interview logic remains controlled by the Python application and Groq integration in the proposed design.

### 7.2 Integration investigation

Before building the video mode, the team must:
1. Create a Beyond Presence developer account.
2. Review the current API documentation and Python SDK.
3. Check whether the account has access to Speech-to-Video, Managed Agents, or both.
4. Create an API key and select an available avatar.
5. Confirm how session creation, LiveKit connection details, browser embedding, audio input, and session termination work.
6. Confirm current pricing, included trial credits/minutes, and overage rules.
7. Build a minimal proof of concept before integrating it into the full interview workflow.

Useful official resources:
- [Beyond Presence developer documentation](https://docs.bey.dev/get-started)
- [Speech-to-Video quickstart](https://docs.bey.dev/get-started/quickstart/speech-to-video)
- [Beyond Presence help centre and pricing FAQ](https://www.beyondpresence.ai/help-center)
- [Beyond Presence Python SDK](https://github.com/bey-dev/bey-python)

### 7.3 Proposed video interaction flow

1. Candidate chooses Video Interview.
2. Backend creates or requests the required avatar/agent session.
3. Backend returns only the client-safe connection details needed by the browser.
4. Browser connects to the approved real-time audio/video transport.
5. Python interview service obtains the next interviewer prompt.
6. Configured speech pipeline converts the prompt to audio.
7. Beyond Presence renders the avatar speaking.
8. Candidate responds through the microphone.
9. Speech-to-text converts the candidate's speech to text.
10. Transcript is submitted to the same answer-processing endpoint used by text mode.
11. Interview service evaluates the answer and prepares the next question.
12. Session ends and the backend stores the final results.

The precise sequence may change depending on the selected Beyond Presence product and SDK. Do not assume that a REST call alone provides a complete browser-based, two-way voice interview.

### 7.4 Fallback behaviour

- If Beyond Presence session creation fails, show a clear error and offer Text Interview.
- If the camera is unavailable but audio works, allow an audio-only fallback if the selected integration supports it.
- If the microphone is unavailable, offer Text Interview.
- If the avatar connection drops, preserve completed answers and allow retry or text-mode continuation.
- Do not lose the candidate's interview progress because the avatar service is unavailable.

### 7.5 Cost and quota controls

Beyond Presence usage may be metered by time or credits depending on the product and plan. The project must:
- Display an estimated session duration before video mode starts, if possible.
- Limit maximum video interview duration for the MVP.
- Track session duration and usage where the API exposes it.
- Avoid starting an avatar session before the candidate confirms video mode.
- Provide text mode as the low-cost fallback.
- Re-check pricing and included credits before a public demo.

---

## 8. Proposed technical architecture

### 8.1 High-level architecture

```text
                   CANDIDATE
                       |
                       v
             WEB APPLICATION UI
       (HTML / CSS / JavaScript or React)
                       |
                 HTTPS / REST
                       |
                       v
              PYTHON BACKEND
                  FastAPI
                       |
       +---------------+----------------+
       |               |                |
       v               v                v
  Resume Service  Interview Service  Report Service
       |               |                |
       v               v                v
 PDF Text Extractor  Prompt Builder  Score Calculator
       |               |                |
       +---------------+----------------+
                       |
                       v
                GROQ API / LLM
       Resume analysis, questions, evaluation
                       |
           +-----------+-----------+
           |                       |
           v                       v
     TEXT INTERVIEW          VIDEO INTERVIEW
     Chat interface          Browser audio/video
                                     |
                                     v
                              BEYOND PRESENCE
                              Avatar / video layer
                                     |
                              Speech pipeline
                           (STT and TTS as configured)

                       |
                       v
                 DATABASE
          SQLite for local MVP;
          PostgreSQL for deployment
```

### 8.2 Recommended technology stack

| Layer | Recommended technology | Purpose |
|---|---|---|
| Programming language | Python 3.11+ (or a version supported by all chosen SDKs) | Main application logic |
| Backend framework | FastAPI | REST APIs and request validation |
| Frontend | HTML, CSS, JavaScript; React is optional | User interface |
| LLM | Groq API + official Python SDK | Resume analysis and interview intelligence |
| PDF processing | PyMuPDF | Extract resume text |
| Data validation | Pydantic | Validate API and LLM JSON structures |
| ORM | SQLAlchemy | Database access |
| Database | SQLite initially; PostgreSQL for deployment | Store sessions and results |
| Video avatar | Beyond Presence | Real-time avatar experience |
| Real-time transport | LiveKit if required by the selected Beyond Presence integration | Audio/video communication |
| Speech-to-text | Provider/API supported by the chosen voice pipeline | Transcribe candidate answers |
| Text-to-speech | Provider/API supported by the chosen voice pipeline | Speak interviewer questions |
| Environment variables | python-dotenv | Local configuration |
| Testing | pytest + FastAPI TestClient | Unit and API testing |
| API documentation | FastAPI OpenAPI / Swagger UI | Explore backend endpoints |
| Version control | Git + GitHub | Source control |

**Frontend note:** “Build in Python” is best interpreted as Python powering the backend and AI logic. A browser still needs HTML/CSS/JavaScript (or a framework such as React) for a polished chat and live video interface. For the simplest Python-focused MVP, use server-rendered HTML templates with a small amount of JavaScript.

### 8.3 Suggested backend modules

- `api/` — route definitions.
- `core/` — settings, environment configuration, security helpers.
- `schemas/` — Pydantic request and response models.
- `services/` — business logic for resume, LLM, interviews, avatar, and reports.
- `prompts/` — versioned prompt templates.
- `models/` — SQLAlchemy database models.
- `repositories/` — database read/write operations.
- `tests/` — unit and integration tests.
- `templates/` and `static/` — UI assets if using server-rendered pages.

### 8.4 Suggested folder structure

```text
ai-interviewer/
|
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── candidate.py
│   │   ├── resume.py
│   │   ├── interview.py
│   │   ├── avatar.py
│   │   └── report.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── schemas/
│   │   ├── candidate.py
│   │   ├── resume.py
│   │   ├── interview.py
│   │   └── evaluation.py
│   │
│   ├── models/
│   │   ├── candidate.py
│   │   ├── interview.py
│   │   └── answer.py
│   │
│   ├── services/
│   │   ├── pdf_service.py
│   │   ├── groq_service.py
│   │   ├── resume_service.py
│   │   ├── question_service.py
│   │   ├── evaluation_service.py
│   │   ├── avatar_service.py
│   │   └── report_service.py
│   │
│   ├── prompts/
│   │   ├── resume_analysis.txt
│   │   ├── question_generation.txt
│   │   ├── follow_up.txt
│   │   ├── technical_evaluation.txt
│   │   └── behavioural_evaluation.txt
│   │
│   ├── repositories/
│   ├── templates/
│   └── static/
│
├── tests/
│   ├── test_resume.py
│   ├── test_interview.py
│   ├── test_evaluation.py
│   └── test_reports.py
│
├── uploads/                 # Private temporary storage; do not commit
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 9. REST API requirements

All endpoints should use JSON unless the request uploads a file. Use consistent HTTP status codes and a standard error response.

### 9.1 Proposed endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/candidates` | Create candidate profile with name and role |
| POST | `/api/resumes/upload` | Upload PDF resume |
| GET | `/api/resumes/{resume_id}` | Retrieve extracted resume profile |
| PATCH | `/api/resumes/{resume_id}` | Confirm or correct extracted profile |
| POST | `/api/interviews` | Create interview session and select mode |
| GET | `/api/interviews/{interview_id}` | Get interview state and progress |
| POST | `/api/interviews/{interview_id}/start` | Start interview and obtain first question |
| POST | `/api/interviews/{interview_id}/answers` | Submit candidate answer |
| POST | `/api/interviews/{interview_id}/end` | End interview |
| GET | `/api/interviews/{interview_id}/report` | Retrieve final report |
| POST | `/api/avatar/session` | Create Beyond Presence session, if needed |
| DELETE | `/api/avatar/session/{session_id}` | End avatar session, if supported |

### 9.2 Example request: create candidate

```json
{
  "name": "Alex",
  "target_role": "Python Developer"
}
```

### 9.3 Example request: create interview

```json
{
  "candidate_id": "candidate_123",
  "resume_id": "resume_123",
  "mode": "text"
}
```

Allowed `mode` values: `text`, `video`.

### 9.4 Example request: submit answer

```json
{
  "question_id": "question_03",
  "answer_text": "A Python decorator is a function that wraps another function..."
}
```

### 9.5 Example response: answer evaluation

```json
{
  "answer_id": "answer_03",
  "score": 82,
  "feedback": {
    "strengths": ["Correct definition", "Relevant explanation"],
    "improvements": ["Include a short practical example"]
  },
  "next_question": {
    "question_id": "question_04",
    "text": "Can you explain how a Python generator differs from a list?"
  },
  "progress": {
    "current": 4,
    "total": 9
  }
}
```

These are illustrative contracts. Final field names and response shapes should be standardised in Pydantic schemas before implementation.

### 9.6 API behaviour

- Validate all request bodies and path parameters.
- Return `400` for invalid input, `404` for missing resources, `413` for oversized uploads, `422` for schema validation errors, and `429` for application-level rate limits.
- Return a controlled `502` or `503` when an upstream AI/avatar provider is unavailable.
- Never return API keys, internal prompts, stack traces, or private file paths.
- Add request IDs to logs to make failures traceable.

---

## 10. Data model

The MVP can use the following logical entities.

### 10.1 Candidate

| Field | Type | Description |
|---|---|---|
| `id` | UUID / string | Unique candidate ID |
| `name` | string | Candidate display name |
| `target_role` | string | Role selected for the interview |
| `created_at` | datetime | Record creation time |

### 10.2 Resume

| Field | Type | Description |
|---|---|---|
| `id` | UUID / string | Unique resume ID |
| `candidate_id` | foreign key | Owner candidate |
| `file_name` | string | Original filename, sanitised |
| `storage_key` | string | Private storage reference |
| `extracted_text` | text | Extracted resume text; retention-limited |
| `profile_json` | JSON | Structured resume analysis |
| `processing_status` | enum | pending / completed / failed |
| `created_at` | datetime | Upload time |

### 10.3 Interview

| Field | Type | Description |
|---|---|---|
| `id` | UUID / string | Unique interview ID |
| `candidate_id` | foreign key | Candidate |
| `resume_id` | foreign key | Resume used |
| `mode` | enum | text / video |
| `status` | enum | created / active / completed / incomplete / failed |
| `current_question_index` | integer | Current progress |
| `started_at` | datetime | Start time |
| `ended_at` | datetime | End time |
| `overall_score` | float, nullable | Final calculated score |

### 10.4 Question

| Field | Type | Description |
|---|---|---|
| `id` | UUID / string | Unique question ID |
| `interview_id` | foreign key | Parent interview |
| `question_text` | text | Question shown to candidate |
| `category` | string | technical / project / problem-solving / behavioural |
| `question_order` | integer | Position in interview |
| `is_follow_up` | boolean | Whether it is a follow-up |

### 10.5 Answer and evaluation

| Field | Type | Description |
|---|---|---|
| `id` | UUID / string | Unique answer ID |
| `question_id` | foreign key | Question answered |
| `answer_text` | text | Typed answer or transcript |
| `score` | float | Answer score |
| `rubric_json` | JSON | Dimension-level scores |
| `feedback_json` | JSON | Strengths and improvement suggestions |
| `created_at` | datetime | Submission time |

### 10.6 Report

| Field | Type | Description |
|---|---|---|
| `id` | UUID / string | Unique report ID |
| `interview_id` | foreign key | Interview |
| `category_scores_json` | JSON | Scores by category |
| `overall_score` | float | Deterministic calculated score |
| `summary` | text | AI-generated qualitative summary |
| `recommendations_json` | JSON | Improvement actions |
| `created_at` | datetime | Report creation time |

---

## 11. Scoring methodology

### 11.1 Per-answer score

For a technical answer, calculate:

`Answer Score = (Relevance × 0.30) + (Technical Accuracy × 0.30) + (Clarity × 0.20) + (Depth × 0.20)`

Each dimension is scored from 0 to 100.

For behavioural questions, use a separate rubric such as:
- Situation/context.
- Candidate's specific action.
- Result or outcome.
- Reflection/learning.
- Relevance and clarity.

### 11.2 Overall score

1. Calculate each answer score in backend code.
2. Group answer scores by question category.
3. Calculate each category score from the evaluated answers in that category.
4. Calculate the overall score using configurable category weights.
5. Round only for display; retain the underlying numeric value.

A category with no evaluated answers should be marked “Not assessed”, not automatically assigned zero. The report must display the number of answers behind each score.

### 11.3 Fairness and limitations

- Use the same rubric for candidates answering the same question type.
- Avoid evaluating accent, appearance, gender, age, or other protected/personal characteristics.
- Do not use facial analysis or emotion recognition.
- Keep feedback evidence-based: link a criticism to something missing or incorrect in the answer.
- Tell users that LLM-generated scores can be imperfect and should be treated as practice guidance.
- Test the scoring prompt against a small set of manually reviewed sample answers before the final demo.

---

## 12. Non-functional requirements

### 12.1 Performance

- Normal API requests should respond promptly; long LLM calls should show a loading state.
- Set explicit timeouts for external API calls.
- Avoid blocking the entire application while a report is generated.
- Keep the text interview usable on ordinary student laptops and mobile browsers.
- Video performance depends on network quality and the external avatar provider.

### 12.2 Reliability

- Retry transient upstream failures with bounded exponential backoff.
- Do not retry invalid requests or non-retryable errors indefinitely.
- Prevent duplicate answer submissions.
- Persist each accepted answer before moving to the next question.
- Maintain interview state on the backend rather than relying only on browser state.
- Provide a text-mode fallback for video integration failures.

### 12.3 Security

- Keep Groq and Beyond Presence API keys on the server.
- Store secrets in environment variables or a deployment secret manager.
- Never commit `.env`, uploaded resumes, database files, or logs containing personal data to Git.
- Validate uploads by content, not only by filename.
- Generate safe server-side filenames and store files outside the public static directory.
- Apply upload size limits and request rate limits.
- Use HTTPS in deployment.
- Restrict access to interview reports to the appropriate candidate/session.
- Avoid logging full resumes, raw transcripts, API keys, or sensitive request payloads.

### 12.4 Privacy

Resumes and interview answers may contain personal information. The application shall:
- Explain what data is processed and which external AI services receive relevant content.
- Obtain user consent before sending resume text or answers to external providers.
- Collect only what is necessary.
- Define a retention period for resumes, transcripts, and reports.
- Provide a delete-session/data option for the MVP where feasible.
- Avoid storing raw video/audio recordings unless there is a clear requirement and explicit consent.
- Prefer storing transcripts and scores rather than recordings.
- Follow applicable institutional requirements and relevant privacy law.

### 12.5 Accessibility and usability

- Use readable typography and clear validation messages.
- Ensure the text interview can be completed without a camera or microphone.
- Provide keyboard-accessible controls.
- Show progress and clear loading/error states.
- Do not rely on colour alone to communicate score status.
- Make the interface responsive for common laptop and mobile screen sizes.

---

## 13. Error and edge-case handling

| Scenario | Expected behaviour |
|---|---|
| User leaves name empty | Show validation message |
| User leaves role empty | Show validation message |
| Non-PDF uploaded | Reject with supported-format message |
| PDF exceeds size limit | Reject with size-limit message |
| Corrupted or password-protected PDF | Show readable processing error |
| Scanned PDF with no text | Explain that OCR is not supported in MVP |
| Resume has very little content | Ask user to review profile; allow them to continue with a warning |
| Groq rate limit reached | Show temporary service-limit message; preserve session |
| Groq returns malformed JSON | Validate, retry a limited number of times, then fail safely |
| Candidate submits empty answer | Ask them to enter an answer |
| Candidate double-clicks submit | Process only one submission |
| Candidate refreshes page | Restore session from backend |
| Candidate ends early | Generate clearly labelled incomplete report |
| Beyond Presence is unavailable | Offer text interview or continue in text mode |
| Microphone permission denied | Explain how to enable it and offer text mode |
| Network disconnects | Preserve accepted answers and allow reconnection |
| No answers evaluated | Show no score and explain that the interview was not completed |

---

## 14. UI / screen requirements

### Screen 1 — Welcome page
- Product name and short description.
- “Start Interview” action.
- Short note that the app provides practice feedback, not hiring decisions.

### Screen 2 — Candidate details
- Name input.
- Target role input.
- Continue button.
- Inline validation.

### Screen 3 — Resume upload
- PDF upload area.
- File name and file-size display.
- Upload/processing progress.
- Error state for invalid files.

### Screen 4 — Resume analysis review
- Resume summary.
- Skills list.
- Projects and experience.
- Missing/unclear information.
- Confirm and continue action.

### Screen 5 — Interview mode
- Text Interview card.
- Video Interview card.
- Microphone/camera requirement note for video.
- Fallback note.

### Screen 6 — Interview room
Text mode:
- Interviewer chat messages.
- Candidate answer field.
- Submit button.
- Question progress.
- End interview action.

Video mode:
- Avatar video area.
- Candidate microphone status.
- Transcript/caption area where supported.
- Connection status.
- Mute and end interview controls.
- Switch-to-text fallback.

### Screen 7 — Processing / report generation
- Clear progress message.
- Prevent duplicate report generation.
- Preserve the interview if report generation fails and allow retry.

### Screen 8 — Final report
- Overall score.
- Category scores.
- Question-by-question evaluation.
- Strengths.
- Improvement areas.
- Suggested learning topics.
- Restart practice action.
- Download report action (P2).

---

## 15. Testing and acceptance plan

### 15.1 Unit tests

- Candidate field validation.
- PDF file validation.
- PDF text extraction.
- Resume profile schema validation.
- Interview question ordering.
- Answer submission and duplicate prevention.
- Score calculation.
- Incomplete-interview handling.
- Report generation from stored evaluations.

### 15.2 Integration tests

- FastAPI to Groq request/response handling.
- Groq JSON response validation.
- Resume upload through the complete processing pipeline.
- Interview creation and answer submission.
- Persistence of session state.
- Beyond Presence session creation and termination, using a test account where available.
- Video-to-transcript-to-answer pipeline.

### 15.3 Manual test scenarios

1. Upload a normal text-based resume and complete a text interview.
2. Upload an invalid file and verify the error.
3. Upload a scanned resume and verify the OCR limitation message.
4. Use a resume with no project section and confirm the system does not invent projects.
5. Answer a technical question correctly and verify the feedback.
6. Give an incomplete answer and verify constructive feedback.
7. End the interview early and verify the incomplete report.
8. Simulate a Groq timeout or rate limit.
9. Simulate a Beyond Presence connection failure and switch to text mode.
10. Refresh the interview page and verify session recovery.

### 15.4 MVP acceptance criteria

The MVP is acceptable when:
- A candidate can enter their name and role.
- A valid PDF resume can be uploaded and parsed.
- The system generates a structured resume profile without inventing facts.
- The candidate can choose text interview mode.
- The application asks a sequence of role-appropriate questions.
- The candidate can submit answers and receive rubric-based feedback.
- The backend calculates a final score from stored evaluations.
- The final report shows strengths and areas for improvement.
- Invalid files and upstream API failures are handled safely.
- API keys are not exposed to the browser or committed to source control.

The video milestone is accepted separately when:
- The app can create and connect to a Beyond Presence avatar session.
- The avatar can deliver interviewer speech through the configured integration.
- Candidate speech can be transcribed and passed to the same interview service.
- A failed video session can fall back to text without losing completed answers.

---

## 16. Development roadmap

A practical sequence for a student project is to build and demonstrate one working end-to-end path before adding real-time video complexity.

| Phase | Work | Deliverable |
|---|---|---|
| 1. Project setup | Create repository, virtual environment, FastAPI app, configuration, and health endpoint | Running Python backend |
| 2. Candidate flow | Build name and target-role form; create candidate endpoint | Candidate setup works |
| 3. Resume processing | Upload validation and PDF text extraction | Resume text available |
| 4. Resume intelligence | Connect Groq; create structured resume profile and review screen | Resume-aware profile |
| 5. Interview engine | Generate interview plan and questions; store session state | Interview questions work |
| 6. Text interview | Chat UI, answer submission, follow-ups, persistence | Complete text interview |
| 7. Evaluation | Rubric prompts, validated scores, deterministic aggregation | Answer feedback and final report |
| 8. Video proof of concept | Test Beyond Presence account, avatar, audio transport, STT/TTS, and custom LLM path | Working isolated video demo |
| 9. Video integration | Connect video session to existing interview engine and add fallback | Video interview mode |
| 10. Quality and deployment | Tests, security review, README, deployment, demo data | Final-year project MVP |

**Suggested priority:** Phases 1–7 first, then 8–10. If time or provider access is limited, a polished text interview with resume analysis and a strong evaluation report is a valid core MVP; present video mode as an additional integration milestone only if it works end to end.

---

## 17. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Groq free-tier rate limits | Interview may stop during a demo | Keep prompts concise, limit retries, cache non-personal reusable content, provide clear errors |
| Model gives inconsistent scores | Candidate feedback may be unreliable | Fixed rubric, structured output, sample-answer testing, deterministic score aggregation |
| Resume parsing errors | Questions may be irrelevant | Show extracted profile for candidate review |
| LLM invents resume details | Misleading interview questions | Require evidence-grounded extraction and represent missing fields explicitly |
| Beyond Presence access or pricing changes | Video feature may be blocked or costly | Validate access early; build text mode first; cap video duration |
| Real-time audio integration complexity | Delays the project | Build a small standalone proof of concept before full integration |
| Network instability | Interrupted interview | Persist every accepted answer and provide reconnection/fallback |
| Privacy concerns | Exposure of personal data | Consent, minimal retention, private storage, server-side secrets |
| Scope becomes too large | MVP not completed | Treat video, PDF export, history, and job-description matching as staged features |

---

## 18. Success metrics

For the academic MVP, measure:
- Percentage of valid resumes successfully processed.
- Percentage of test interviews completed without application errors.
- Percentage of generated questions judged relevant to the selected role by manual reviewers.
- Percentage of LLM evaluations that pass schema validation.
- Score-calculation correctness against manually calculated test cases.
- Successful video-session connection rate during controlled tests.
- Candidate feedback on whether the report is understandable and actionable.

Do not use “candidate hiring success” as an MVP success metric; the application is a practice tool and does not control recruitment outcomes.

---

## 19. Demo plan

A reliable final-year project demonstration should follow one prepared scenario:

1. Open the application.
2. Enter a sample candidate name and “Python Developer” as the role.
3. Upload a prepared text-based PDF resume.
4. Show the extracted skills and project summary.
5. Select Text Interview.
6. Answer one project question, one technical question, and one behavioural question.
7. Show a follow-up question.
8. Complete the interview.
9. Show the overall score, category scores, and specific improvement suggestions.
10. If the Beyond Presence integration is stable, repeat a short video-mode demonstration.

Keep a recorded backup of the video integration demo in case the external service or network is unavailable during the academic presentation. Clearly label any recording as a backup demonstration, not a live session.

---

## 20. Environment configuration

Create a local `.env` file and add it to `.gitignore`.

Example `.env.example`:

```env
APP_NAME=AI Interviewer
APP_ENV=development
SECRET_KEY=replace_with_a_secure_random_value
DATABASE_URL=sqlite:///./ai_interviewer.db

GROQ_API_KEY=replace_with_your_groq_api_key
GROQ_MODEL=replace_with_a_current_supported_model

BEYOND_PRESENCE_API_KEY=replace_with_your_beyond_presence_key
BEYOND_PRESENCE_AVATAR_ID=replace_with_your_avatar_id

MAX_RESUME_SIZE_MB=5
MAX_INTERVIEW_QUESTIONS=9
```

Do not put real API keys in `.env.example`, frontend JavaScript, GitHub commits, screenshots, or project documentation. The exact model ID, avatar ID, and any LiveKit or speech-provider configuration must be selected from the current provider dashboards and documentation.

---

## 21. Suggested Python dependencies

Start with only the packages needed for the current phase. Exact versions should be pinned after confirming compatibility in the project environment.

```text
fastapi
uvicorn[standard]
groq
pymupdf
pydantic
pydantic-settings
python-dotenv
sqlalchemy
python-multipart
httpx
pytest
```

Add the Beyond Presence Python SDK and any LiveKit or speech packages only after confirming the integration route and following the provider's current quickstart. Avoid installing every possible package at the beginning.

---

## 22. Future enhancements

Possible post-MVP improvements:
- Paste a job description and compare it with the resume.
- Add interview difficulty levels: beginner, intermediate, advanced.
- Add separate technical, HR, and mixed interview modes.
- Add coding questions and a safe code-execution sandbox.
- Add report PDF export.
- Add interview history and progress charts.
- Add multiple languages.
- Add OCR for scanned resumes.
- Add a curated question bank to improve consistency.
- Add recruiter/admin analytics only with appropriate consent and access controls.

---

## 23. Final recommended implementation decision

Build the product around a **single Python interview engine** shared by both modes:

- **Text mode:** browser chat → FastAPI → interview service → Groq → evaluation service → database.
- **Video mode:** browser audio/video → Beyond Presence and configured speech transport → Python interview service / Groq → avatar speech output → evaluation service → database.

This shared-engine design is important. It ensures that text and video interviews use the same questions, session state, scoring rubric, and report-generation logic. Beyond Presence should enhance the interview experience, not require a separate scoring system.

For the first working release, prioritise this order:

1. FastAPI backend.
2. PDF resume extraction.
3. Groq resume analysis.
4. Resume-aware question generation.
5. Text chatbot interview.
6. Rubric-based answer evaluation.
7. Final score and report.
8. Beyond Presence video integration.

That sequence provides a demonstrable AI project even if video integration takes longer than expected.

---

## 24. Official technical references

These links should be rechecked during implementation because provider APIs, SDKs, model availability, pricing, and rate limits can change.

- Groq — [Text generation / chat completions](https://console.groq.com/docs/text-chat)
- Groq — [API reference](https://console.groq.com/docs/api-reference)
- Groq — [Rate limits](https://console.groq.com/docs/rate-limits)
- Beyond Presence — [Developer getting started](https://docs.bey.dev/get-started)
- Beyond Presence — [Speech-to-Video quickstart](https://docs.bey.dev/get-started/quickstart/speech-to-video)
- Beyond Presence — [Help centre and pricing FAQ](https://www.beyondpresence.ai/help-center)
- Beyond Presence — [Python SDK repository](https://github.com/bey-dev/bey-python)
- FastAPI — [Official documentation](https://fastapi.tiangolo.com/)
- PyMuPDF — [Official documentation](https://pymupdf.readthedocs.io/)

---

**End of PRD**
