from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas.cover_letter import CoverLetterGenerate
from services.cover_letter_services import generate_cover_letter
from core.dependencies import get_db, get_current_user
from models.user import User
from schemas.cover_letter import CoverLetterSave, CoverLetterResponse
from models.cover_letter import CoverLetter
from datetime import datetime
from services.pdf_renderer import render_cover_letter_to_pdf
import uuid,os
from fastapi.responses import FileResponse

cover_letter_router = APIRouter()

@cover_letter_router.post("/generate")
def generate_letter(input_data: CoverLetterGenerate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    content = generate_cover_letter(input_data.dict())
    return {
        "cover_letter": content
    }

@cover_letter_router.post("/save", response_model=CoverLetterResponse)
def save_cover_letter(data: CoverLetterSave, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    letter = CoverLetter(
        user_id=current_user.id,
        job_title=data.job_title,
        company=data.company,
        content=data.content,
        created_at=datetime.utcnow()
    )
    db.add(letter)
    db.commit()
    db.refresh(letter)
    return letter

@cover_letter_router.get("/download/{id}")
def download_cover_letter(id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    letter = db.query(CoverLetter).filter(CoverLetter.id == id, CoverLetter.user_id == current_user.id).first()
    if not letter:
        raise HTTPException(status_code=404, detail="Cover letter not found")

    context = {
        "job_title": letter.job_title,
        "company": letter.company,
        "content": letter.content
    }

    filename = f"{uuid.uuid4()}.pdf"
    output_path = f"generated_pdfs/{filename}"
    os.makedirs("generated_pdfs", exist_ok=True)

    render_cover_letter_to_pdf(context, output_path)
    return FileResponse(output_path, filename="cover_letter.pdf", media_type="application/pdf")
