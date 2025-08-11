from typing import Optional
from langchain_openai import ChatOpenAI
from services.vectorstore import retrieve_similar_resumes
from langchain.prompts import ChatPromptTemplate
from core.config import config
import os

llm = ChatOpenAI(model="gpt-4o-mini",temperature=0.5,openai_api_key=config.OPENAI_API_KEY)

def generate_resume(data:dict,user_id:int) -> str:
    similar_chunks = retrieve_similar_resumes(data.get("summary", ""), user_id)
    context_text = "\n\n".join([doc.page_content for doc in similar_chunks])

    prompt = ChatPromptTemplate.from_template("""
You are a professional resume writer. Generate a clean, ATS-friendly resume based on the details provided below:

Name: {name}
Email: {email}
Phone: {phone}
LinkedIn: {linkedin}
GitHub: {github}

Summary:
{summary}

Skills:
{skills}

Experience:
{experience}

Education:
{education}

Projects:
{projects}

Format the response clearly in resume style using sections and bullet points.
""")
    

    messages = prompt.format_messages(
        context=context_text,
        **data
    )

    response = llm(messages)
    return response.content

def generate_resume_from_jd(jd_text: str, base_resume: Optional[str] = None) -> dict:
    prompt = ChatPromptTemplate.from_template("""
You are a professional resume assistant.

Generate a complete resume tailored to the following job description.

Job Description:
{jd}

{base_resume_section}

Return the resume as structured JSON with these keys:
- name
- email
- phone
- linkedin
- github
- summary
- skills (as a list of strings)
- experience (as list of objects with: company, position, duration, details[])
- education (as list of objects with: institute, degree, duration)
- projects (as list of objects with: title, details[])

Use realistic placeholder data if missing.
""")

    messages = prompt.format_messages(
        jd=jd_text,
        base_resume_section=f"The candidate's base resume is:\n{base_resume}" if base_resume else ""
    )

    response = llm(messages)

    try:
        import json
        data = json.loads(response.content)
    except Exception:
        raise ValueError("AI response is not valid JSON")

    return data
