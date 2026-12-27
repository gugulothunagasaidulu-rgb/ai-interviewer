from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.answer import Answer, Question, Report
from app.models.interview import Interview
from app.models.candidate import Candidate
from app.models.database import utcnow
import uuid


def generate_report(db: Session, interview: Interview) -> Report:
    existing = db.query(Report).filter(Report.interview_id == interview.id).first()
    if existing:
        return existing

    questions = db.query(Question).filter(Question.interview_id == interview.id).order_by(Question.question_order).all()
    grouped = defaultdict(list)
    answer_rows = []
    for question in questions:
        answer = db.query(Answer).filter(Answer.question_id == question.id).first()
        if answer:
            grouped[question.category].append(answer.score)
            answer_rows.append((question, answer))

    category_labels = {
        "project": "Resume and project explanation",
        "technical": "Role-specific technical knowledge",
        "problem-solving": "Problem-solving and reasoning",
        "behavioural": "Behavioural responses",
    }
    category_scores = {}
    category_weights = {
        "project": 0.25,
        "technical": 0.30,
        "problem-solving": 0.25,
        "behavioural": 0.20,
    }
    weighted = 0.0
    weight_total = 0.0
    for key, label in category_labels.items():
        scores = grouped.get(key, [])
        if scores:
            value = round(sum(scores) / len(scores), 1)
            category_scores[label] = {"score": value, "answer_count": len(scores)}
            weighted += value * category_weights[key]
            weight_total += category_weights[key]
        else:
            category_scores[label] = {"score": None, "answer_count": 0}

    overall = round(weighted / weight_total, 1) if weight_total else 0.0
    strengths = []
    improvements = []
    topics = []
    for _, answer in answer_rows:
        strengths.extend(answer.feedback_json.get("strengths", [])[:1])
        improvements.extend(answer.feedback_json.get("improvements", [])[:1])
        topics.extend(answer.feedback_json.get("topics_to_revise", [])[:1])

    candidate = db.query(Candidate).filter(Candidate.id == interview.candidate_id).first()
    status_label = "Incomplete interview" if interview.status == "incomplete" else "Completed interview"
    summary = (
        f"{status_label}. {candidate.name if candidate else 'Candidate'} answered "
        f"{len(answer_rows)} of {len(questions)} planned questions for the "
        f"{candidate.target_role if candidate else 'selected role'} role."
    )
    report = Report(
        id=f"report_{uuid.uuid4().hex}",
        interview_id=interview.id,
        category_scores_json=category_scores,
        overall_score=overall,
        summary=summary,
        recommendations_json=list(dict.fromkeys(improvements + topics))[:8],
    )
    interview.overall_score = overall
    interview.ended_at = utcnow()
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
