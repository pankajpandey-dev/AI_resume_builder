from sqlalchemy import Column , Integer, String, DateTime
from core.database import Base
from sqlalchemy.orm import relationship
from datetime import datetime
class User(Base):
    __tablename__="users"

    id = Column(Integer,primary_key=True,index= True)
    email = Column(String,unique=True,index=True, nullable=False)
    username = Column(String, nullable=False)
    hashed_password = Column(String,nullable=False)
    created_At = Column(DateTime, default=datetime.utcnow)
    updated_At = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    resumes = relationship("Resume",back_populates="user",cascade="all,delete")
    cover_letters = relationship("CoverLetter",back_populates="user",cascade="all,delete")
    job_scores = relationship("JobScore", back_populates="user", cascade="all, delete")
