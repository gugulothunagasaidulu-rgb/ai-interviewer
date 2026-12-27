import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.answer import Answer, Question
from app.models.candidate import Candidate
from app.models.database import get_db, utcnow
from app.models.interview import Interview, Resume
from app.schemas.interview import AnswerSubmit, InterviewCreate
from app.services.evaluation_service import EvaluationService
from app.services.question_service import QuestionService
from app.services.report_service import generate_report

router = APIRouter(prefix="/api/interviews", tags=["interviews"])


@router.get("")
def list_interviews(db: Session = Depends(get_db)):
    rows = db.query(Interview).order_by(Interview.started_at.desc().nullslast()).all()
    result = []
    for interview in rows:
        candidate = db.query(Candidate).filter(Candidate.id == interview.candidate_id).first()
        result.append({
            "id": interview.id,
            "candidate_name": candidate.name if candidate else "",
            "target_role": candidate.target_role if candidate else "",
            "mode": interview.mode,
            "status": interview.status,
            "overall_score": interview.overall_score,
        })
    return result


@router.post("")
async def create_interview(payload: InterviewCreate, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == payload.candidate_id).first()
    resume = db.query(Resume).filter(Resume.id == payload.resume_id).first()
    if not candidate:
        raise HTTPException(404, "Candidate not found")
    if not resume:
        raise HTTPException(404, "Resume not found")
    interview = Interview(
        id=f"interview_{uuid.uuid4().hex}",
        candidate_id=payload.candidate_id,
        resume_id=payload.resume_id,
        mode=payload.mode,
        status="created",
        current_question_index=0,
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return {"id": interview.id, "mode": interview.mode, "status": interview.status}


@router.get("/{interview_id}")
def get_interview(interview_id: str, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(404, "Interview not found")
    questions = db.query(Question).filter(Question.interview_id == interview_id).count()
    return {
        "id": interview.id,
        "mode": interview.mode,
        "status": interview.status,
        "current_question_index": interview.current_question_index,
        "total": questions or settings.max_interview_questions,
        "overall_score": interview.overall_score,
    }


@router.post("/{interview_id}/start")
async def start_interview(interview_id: str, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(404, "Interview not found")
    if interview.status == "created":
        resume = db.query(Resume).filter(Resume.id == interview.resume_id).first()
        candidate = db.query(Candidate).filter(Candidate.id == interview.candidate_id).first()
        plan = await QuestionService().create_plan(candidate.target_role, resume.profile_json)
        plan = plan[:settings.max_interview_questions]
        for index, item in enumerate(plan):
            db.add(Question(
                id=f"question_{uuid.uuid4().hex}",
                interview_id=interview.id,
                question_text=item["text"],
                category=item["category"],
                question_order=index,
                is_follow_up=False,
            ))
        interview.status = "active"
        interview.started_at = utcnow()
        db.commit()

    questions = db.query(Question).filter(Question.interview_id == interview_id).order_by(Question.question_order).all()
    if not questions:
        raise HTTPException(503, "No interview questions are available")
    index = min(interview.current_question_index, len(questions) - 1)
    question = questions[index]
    return {
        "question_id": question.id,
        "text": question.question_text,
        "category": question.category,
        "progress": {"current": index + 1, "total": len(questions)},
    }


@router.post("/{interview_id}/answers")
async def submit_answer(interview_id: str, payload: AnswerSubmit, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(404, "Interview not found")
    question = db.query(Question).filter(Question.id == payload.question_id, Question.interview_id == interview_id).first()
    if not question:
        raise HTTPException(404, "Question not found")
    existing = db.query(Answer).filter(Answer.question_id == question.id).first()
    if existing:
        raise HTTPException(409, "This answer has already been submitted")

    answer_text = payload.answer_text.strip()
    if not answer_text:
        raise HTTPException(400, "Enter an answer")
    evaluation = await EvaluationService().evaluate(question.question_text, question.category, answer_text)
    answer = Answer(
        id=f"answer_{uuid.uuid4().hex}",
        question_id=question.id,
        answer_text=answer_text,
        score=evaluation["score"],
        rubric_json=evaluation["rubric"],
        feedback_json={
            "strengths": evaluation["strengths"],
            "improvements": evaluation["improvements"],
            "topics_to_revise": evaluation["topics_to_revise"],
        },
    )
    db.add(answer)

    questions = db.query(Question).filter(Question.interview_id == interview_id).order_by(Question.question_order).all()
    next_index = question.question_order + 1
    interview.current_question_index = next_index
    if next_index >= len(questions):
        interview.status = "completed"
        db.commit()
        db.refresh(interview)
        next_question = None
        progress = {"current": len(questions), "total": len(questions)}
    else:
        db.commit()
        db.refresh(interview)
        next_question_row = questions[next_index]
        next_question = {"question_id": next_question_row.id, "text": next_question_row.question_text}
        progress = {"current": next_index + 1, "total": len(questions)}

    return {
        "answer_id": answer.id,
        "score": evaluation["score"],
        "feedback": {
            "strengths": evaluation["strengths"],
            "improvements": evaluation["improvements"],
            "topics_to_revise": evaluation["topics_to_revise"],
        },
        "rubric": evaluation["rubric"],
        "next_question": next_question,
        "progress": progress,
    }


@router.post("/{interview_id}/end")
def end_interview(interview_id: str, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(404, "Interview not found")
    interview.status = "incomplete"
    db.commit()
    report = generate_report(db, interview)
    return {"status": interview.status, "report_id": report.id}


@router.get("/{interview_id}/report")
def get_report(interview_id: str, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(404, "Interview not found")
    candidate = db.query(Candidate).filter(Candidate.id == interview.candidate_id).first()
    report = generate_report(db, interview)
    questions = db.query(Question).filter(Question.interview_id == interview_id).order_by(Question.question_order).all()
    evaluations = []
    for question in questions:
        answer = db.query(Answer).filter(Answer.question_id == question.id).first()
        if answer:
            evaluations.append({
                "question": question.question_text,
                "category": question.category,
                "answer": answer.answer_text,
                "score": answer.score,
                "feedback": answer.feedback_json,
                "rubric": answer.rubric_json,
            })
    return {
        "id": report.id,
        "candidate_name": candidate.name if candidate else "",
        "target_role": candidate.target_role if candidate else "",
        "mode": interview.mode,
        "status": interview.status,
        "summary": report.summary,
        "overall_score": report.overall_score,
        "category_scores": report.category_scores_json,
        "recommendations": report.recommendations_json,
        "evaluations": evaluations,
        "questions_answered": len(evaluations),
        "questions_total": len(questions),
    }
