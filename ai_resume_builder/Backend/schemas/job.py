from pydantic import BaseModel, HttpUrl
from typing import Optional, Dict

class JDFromUrl(BaseModel):
    url: HttpUrl

class JDFromText(BaseModel):
    jd_text: str

class ScoreRequest(BaseModel):
    jd_text: str
    resume_id: Optional[int] = None
    resume_text: Optional[str] = None

class ScoreUploadResponse(BaseModel):
    id: int
    overall_score: int
    breakdown: Dict[str, int]
    suggestions: str

class ScoreResponse(ScoreUploadResponse):
    # full response for get-by-id
    jd_text: str
    resume_text: str
