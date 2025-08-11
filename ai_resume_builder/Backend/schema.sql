from typing import List, Optional

from sqlalchemy import DateTime, ForeignKeyConstraint, Index, Integer, JSON, PrimaryKeyConstraint, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import datetime

class Base(DeclarativeBase):
    pass


class Users(Base):
    __tablename__ = 'users'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='users_pkey'),
        Index('ix_users_email', 'email', unique=True),
        Index('ix_users_id', 'id')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String)
    username: Mapped[str] = mapped_column(String)
    hashed_password: Mapped[str] = mapped_column(String)
    created_At: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    updated_At: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)

    cover_letters: Mapped[List['CoverLetters']] = relationship('CoverLetters', back_populates='user')
    job_scores: Mapped[List['JobScores']] = relationship('JobScores', back_populates='user')
    resumes: Mapped[List['Resumes']] = relationship('Resumes', back_populates='user')


class CoverLetters(Base):
    __tablename__ = 'cover_letters'
    __table_args__ = (
        ForeignKeyConstraint(['user_id'], ['users.id'], name='cover_letters_user_id_fkey'),
        PrimaryKeyConstraint('id', name='cover_letters_pkey'),
        Index('ix_cover_letters_id', 'id')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    job_title: Mapped[str] = mapped_column(String)
    company: Mapped[str] = mapped_column(String)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime)

    user: Mapped['Users'] = relationship('Users', back_populates='cover_letters')


class JobScores(Base):
    __tablename__ = 'job_scores'
    __table_args__ = (
        ForeignKeyConstraint(['user_id'], ['users.id'], name='job_scores_user_id_fkey'),
        PrimaryKeyConstraint('id', name='job_scores_pkey'),
        Index('ix_job_scores_id', 'id')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    jd_source_type: Mapped[str] = mapped_column(String)
    jd_text: Mapped[str] = mapped_column(Text)
    resume_source: Mapped[str] = mapped_column(String)
    resume_text: Mapped[str] = mapped_column(Text)
    overall_score: Mapped[int] = mapped_column(Integer)
    breakdown: Mapped[dict] = mapped_column(JSON)
    suggestions: Mapped[str] = mapped_column(Text)
    jd_url: Mapped[Optional[str]] = mapped_column(String)
    resume_id: Mapped[Optional[int]] = mapped_column(Integer)
    created_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)

    user: Mapped['Users'] = relationship('Users', back_populates='job_scores')


class Resumes(Base):
    __tablename__ = 'resumes'
    __table_args__ = (
        ForeignKeyConstraint(['user_id'], ['users.id'], name='resumes_user_id_fkey'),
        PrimaryKeyConstraint('id', name='resumes_pkey'),
        Index('ix_resumes_id', 'id')
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)

    user: Mapped['Users'] = relationship('Users', back_populates='resumes')
