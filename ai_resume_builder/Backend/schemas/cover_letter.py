from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CoverLetterGenerate(BaseModel):
    job_title:str
    company: Optional[str]=""
    resume_summary: Optional[str]=""
    tone: Optional[str] = "formal"


class CoverLetterSave(BaseModel):
    job_title: str
    company: Optional[str]
    content: str

class CoverLetterResponse(BaseModel):
    id: int
    job_title: str
    company: Optional[str]
    content: str
    created_at: datetime

    class Config:
        from_attributes = True  