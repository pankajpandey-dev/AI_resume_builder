from pydantic import BaseModel
from typing import Optional,List
from datetime import datetime

class ResumeCreated(BaseModel):
    title:str
    content: str

class ResumeInput(BaseModel):
    name: str
    email: str
    phone: str
    linkedin: Optional[str]
    github: Optional[str]
    skills: List[str]
    experience: List[str]
    education: List[str]
    projects: List[str]
    summary: Optional[str] = None

class ResumeSave(BaseModel):
    title: str
    content: str

class ResumeFromJDRequest(BaseModel):
    jd_text: str
    resume_id: Optional[int] = None

class ResumeFromJDAndSaveRequest(ResumeFromJDRequest):
    title: str 

class ResumeResponse(BaseModel):
    id:int
    title:str
    content:str
    created_at:datetime

    class Config:
        from_attributes = True
