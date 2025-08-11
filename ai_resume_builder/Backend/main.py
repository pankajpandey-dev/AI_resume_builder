from fastapi import FastAPI
from routes.auth import auth_router
from core.database import engine,Base
from routes.resume import resume_router
from routes.cover_letter import cover_letter_router
from routes.job import job_router

Base.metadata.create_all(bind=engine)
app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello, Backend works fine"}
app.include_router(auth_router,prefix="/auth")
app.include_router(resume_router,prefix="/resume",tags=["Resume"])
app.include_router(cover_letter_router,prefix="/cover_letter",tags=["Cover Letter"])
app.include_router(job_router, prefix="/job", tags=["Job Scoring"])
