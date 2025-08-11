import json
from typing import Optional
from pypdf import PdfReader
from sqlalchemy.orm import Session
from models.resume import Resume

def resume_json_to_text(content: str) -> str:
    try:
        data = json.loads(content)
    except Exception:
        return content  # already plain text

    parts = [data.get("summary", "")]
    parts += data.get("skills", [])
    for exp in data.get("experience", []):
        parts.append(f'{exp.get("position","")} - {exp.get("company","")} ({exp.get("duration","")})')
        parts += exp.get("details", [])
    for edu in data.get("education", []):
        parts.append(f'{edu.get("degree","")} - {edu.get("institute","")} ({edu.get("duration","")})')
    for proj in data.get("projects", []):
        parts.append(proj.get("title", ""))
        parts += proj.get("details", [])
    return "\n".join([p for p in parts if p])

def get_resume_text_from_id(db: Session, resume_id: int, user_id: int) -> Optional[str]:
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == user_id).first()
    if not resume:
        return None
    return resume_json_to_text(resume.content)

def extract_pdf_text(file) -> str:
    reader = PdfReader(file)
    txt = []
    for page in reader.pages:
        txt.append(page.extract_text() or "")
    return "\n".join(txt)
