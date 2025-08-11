from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from core.dependencies import get_db,get_current_user
from schemas.resume import ResumeCreated, ResumeFromJDAndSaveRequest, ResumeFromJDRequest, ResumeResponse, ResumeInput, ResumeSave
from models.resume import Resume
from models.user import User
from typing import List
from services.job.resume_render import get_resume_text_from_id
from services.resume_services import generate_resume,generate_resume_from_jd
from datetime import datetime
from fastapi.responses import FileResponse
from services.pdf_renderer import render_resume_to_pdf
import os
import uuid,json
from services.vectorstore import index_resume


resume_router = APIRouter()


def _to_plain_text(content: str) -> str:
    """Turn the JSON you store in `content` into a single string for embeddings.
       If it's already plain text, just return it."""
    try:
        data = json.loads(content)
    except Exception:
        return content  # it's already a string

    parts = []
    parts.append(data.get("summary", ""))

    parts.extend(data.get("skills", []))

    for exp in data.get("experience", []):
        parts.append(f'{exp.get("position","")} - {exp.get("company","")} ({exp.get("duration","")})')
        parts.extend(exp.get("details", []))

    for edu in data.get("education", []):
        parts.append(f'{edu.get("degree","")} - {edu.get("institute","")} ({edu.get("duration","")})')

    for proj in data.get("projects", []):
        parts.append(proj.get("title", ""))
        parts.extend(proj.get("details", []))

    return "\n".join([p for p in parts if p])

@resume_router.post("/create",response_model=ResumeResponse)
def create_resume(data: ResumeCreated,db:Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    resume = Resume(
        user_id=current_user.id,
        title= data.title,
        content= data.content
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume

@resume_router.get("/list",response_model=List[ResumeResponse])
def List_resumes(db:Session=Depends(get_db),current_user:User = Depends(get_current_user)):
    return db.query(Resume).filter(Resume.user_id == current_user.id).all()


@resume_router.get("/{id}", response_model=ResumeResponse)
def get_resume(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume = db.query(Resume).filter(Resume.id == id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume

@resume_router.delete("/delete/{id}")
def delete_resume(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume = db.query(Resume).filter(Resume.id == id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    db.delete(resume)
    db.commit()
    return {"message": "Resume deleted successfully"}


@resume_router.post("/generate")
def generate_ai_resume(input_data: ResumeInput, current_user: User = Depends(get_current_user)):
    resume_text = generate_resume(input_data.dict(),current_user.id)
    return {"resume": resume_text}

@resume_router.post("/save", response_model=ResumeResponse)
def save_resume(data: ResumeSave, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume = Resume(
        user_id=current_user.id,
        title=data.title,
        content=data.content,
        created_at=datetime.utcnow()
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    try:
        plain_text = _to_plain_text(resume.content)
        index_resume(plain_text, current_user.id)
    except Exception as e:
        # Don't fail the request if embedding/indexing fails
        # Optionally log this
        pass

    return resume
    return resume

@resume_router.get("/download/{id}")
def download_resume(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume = db.query(Resume).filter(Resume.id == id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    try:
        # Try loading structured JSON from the resume.content
        context = json.loads(resume.content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Resume content is not in valid JSON format")

    # Ensure all required keys exist in context to avoid template crash
    default_keys = ["name", "email", "phone", "linkedin", "github", "summary", "skills", "experience", "education", "projects"]
    for key in default_keys:
        context.setdefault(key, "" if key in ["name", "email", "phone", "linkedin", "github", "summary"] else [])

    filename = f"{uuid.uuid4()}.pdf"
    output_path = f"generated_pdfs/{filename}"
    os.makedirs("generated_pdfs", exist_ok=True)

    render_resume_to_pdf(context, output_path)

    return FileResponse(output_path, filename="resume.pdf", media_type="application/pdf")


@resume_router.post("/generate-from-jd")
def generate_from_jd(
    data: ResumeFromJDRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    base_resume_text = None
    if data.resume_id:
        base_resume_text = get_resume_text_from_id(db, data.resume_id, current_user.id)
        if not base_resume_text:
            raise HTTPException(status_code=404, detail="Base resume not found or not owned")

    try:
        generated = generate_resume_from_jd(data.jd_text, base_resume_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Resume generation failed: {str(e)}")

    return generated  # full structured JSON for preview/save/export

@resume_router.post("/generate-from-jd/save", response_model=ResumeResponse)
def generate_from_jd_and_save(
    data: ResumeFromJDAndSaveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    base_resume_text = None
    if data.resume_id:
        base_resume_text = get_resume_text_from_id(db, data.resume_id, current_user.id)
        if not base_resume_text:
            raise HTTPException(status_code=404, detail="Base resume not found or not owned")

    # 1) Generate
    try:
        generated_json = generate_resume_from_jd(data.jd_text, base_resume_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Resume generation failed: {str(e)}")

    # 2) Save (store the structured JSON as string in DB)
    resume = Resume(
        user_id=current_user.id,
        title=data.title,
        content=json.dumps(generated_json),
        created_at=datetime.utcnow()
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    # 3) Index for RAG
    try:
        # You already have a helper `_to_plain_text` in your /save route — reuse it if you want.
        # Quick inline version:
        def flatten_generated(g):
            parts = [g.get("summary", "")]
            parts += g.get("skills", [])
            for exp in g.get("experience", []):
                parts.append(f'{exp.get("position","")} - {exp.get("company","")} ({exp.get("duration","")})')
                parts += exp.get("details", [])
            for edu in g.get("education", []):
                parts.append(f'{edu.get("degree","")} - {edu.get("institute","")} ({edu.get("duration","")})')
            for proj in g.get("projects", []):
                parts.append(proj.get("title", ""))
                parts += proj.get("details", [])
            return "\n".join([p for p in parts if p])

        index_resume(flatten_generated(generated_json), current_user.id)
    except Exception:
        # don't break the request if indexing fails
        pass

    return resume
