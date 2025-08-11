from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base

class JobScore(Base):
    __tablename__ = "job_scores"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    jd_source_type = Column(String, nullable=False)  # "url" | "text"
    jd_url = Column(String, nullable=True)
    jd_text = Column(Text, nullable=False)

    resume_source = Column(String, nullable=False)   # "db" | "pdf" | "text"
    resume_id = Column(Integer, nullable=True)
    resume_text = Column(Text, nullable=False)

    overall_score = Column(Integer, nullable=False)
    breakdown = Column(JSON, nullable=False)         # {skills: 80, experience: 70, ...}
    suggestions = Column(Text, nullable=False)       # AI suggestions
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="job_scores")
