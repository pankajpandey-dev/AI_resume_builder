from sqlalchemy import Column, Integer,String,Text,ForeignKey,DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base

class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"),nullable=False)
    job_title= Column(String,nullable=False)
    company = Column(String,nullable=False)
    content = Column(Text,nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User",back_populates="cover_letters")
    