from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import os

llm = ChatOpenAI(
    temperature=0.7,
    model="gpt-4",  # or "gpt-4o" if available
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

def generate_cover_letter(data: dict) -> str:
    prompt = ChatPromptTemplate.from_template("""
You are a professional career assistant. Write a {tone} cover letter for a candidate applying to the role of {job_title} at {company}.

Here is the candidate's resume summary:

"{resume_summary}"

Make sure the letter is polite, enthusiastic, and tailored to the role. Address it generically if the hiring manager name is not given.
""")

    messages = prompt.format_messages(
        tone=data.get("tone", "formal"),
        job_title=data["job_title"],
        company=data.get("company", "the company"),
        resume_summary=data.get("resume_summary", "")
    )

    response = llm(messages)
    return response.content
