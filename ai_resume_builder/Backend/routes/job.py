from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from core.dependencies import get_db, get_current_user
from models.user import User
from models.job_score import JobScore
from schemas.job import JDFromUrl, JDFromText, ScoreRequest, ScoreResponse, ScoreUploadResponse
from services.job.jd_fetcher import fetch_jd_from_url
from services.job.resume_render import get_resume_text_from_id, extract_pdf_text
from services.job.job_score import score_resume_against_jd

job_router = APIRouter()

@job_router.post("/parse-url")
def parse_job_url(body: JDFromUrl):
    jd_text = fetch_jd_from_url(body.url)
    if not jd_text:
        raise HTTPException(400, "Could not extract JD from URL")
    return {"jd_text": jd_text}

@job_router.post("/score", response_model=ScoreUploadResponse)
def score_job(body: ScoreRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not body.jd_text.strip():
        raise HTTPException(400, "jd_text is required")

    if body.resume_id:
        resume_text = get_resume_text_from_id(db, body.resume_id, current_user.id)
        if not resume_text:
            raise HTTPException(404, "resume_id not found or not owned by user")
        resume_source = "db"
    elif body.resume_text:
        resume_text = body.resume_text
        resume_source = "text"
    else:
        raise HTTPException(400, "Provide either resume_id or resume_text")

    overall, breakdown, suggestions = score_resume_against_jd(resume_text, body.jd_text)

    row = JobScore(
        user_id=current_user.id,
        jd_source_type="text",
        jd_text=body.jd_text,
        resume_source=resume_source,
        resume_id=body.resume_id,
        resume_text=resume_text,
        overall_score=overall,
        breakdown=breakdown,
        suggestions=suggestions
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return ScoreUploadResponse(
        id=row.id,
        overall_score=row.overall_score,
        breakdown=row.breakdown,
        suggestions=row.suggestions
    )

@job_router.post("/score/upload", response_model=ScoreUploadResponse)
async def score_job_with_pdf(
    jd_text: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not jd_text.strip():
        raise HTTPException(400, "jd_text is required")

    if file.content_type not in ["application/pdf"]:
        raise HTTPException(400, "Only PDF is supported")

    resume_text = extract_pdf_text(file.file)

    overall, breakdown, suggestions = score_resume_against_jd(resume_text, jd_text)

    row = JobScore(
        user_id=current_user.id,
        jd_source_type="text",
        jd_text=jd_text,
        resume_source="pdf",
        resume_text=resume_text,
        overall_score=overall,
        breakdown=breakdown,
        suggestions=suggestions
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return ScoreUploadResponse(
        id=row.id,
        overall_score=row.overall_score,
        breakdown=row.breakdown,
        suggestions=row.suggestions
    )
