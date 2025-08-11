import os
import numpy as np
from typing import Dict, Tuple
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

_embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
_llm = ChatOpenAI(model="gpt-4", temperature=0.2, openai_api_key=os.getenv("OPENAI_API_KEY"))

def _embed(text: str) -> np.ndarray:
    if not text.strip():
        return np.zeros(1536)  # fallback, or raise
    vec = _embeddings.embed_query(text)
    return np.array(vec, dtype=np.float32)

def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)

def score_resume_against_jd(resume_text: str, jd_text: str) -> Tuple[int, Dict[str, int], str]:
    # Embedding similarity
    e_resume = _embed(resume_text)
    e_jd = _embed(jd_text)
    sim = cosine_sim(e_resume, e_jd)  # 0..1

    # Ask LLM for structured rubric & suggestions
    prompt = ChatPromptTemplate.from_template("""
You are an ATS scoring assistant. Compare the following Resume and Job Description, and return:

1) A 0-100 overall score.
2) A sub-score breakdown as integers out of 100 for:
   - skills_match
   - experience_alignment
   - keywords_coverage
   - seniority_fit
   - education_alignment
3) 5-8 actionable suggestions to improve the resume.

Resume:
{resume}

Job Description:
{jd}

Also consider this embedding cosine similarity (0-1): {sim}

Return JSON ONLY with keys: overall, breakdown, suggestions (as a bullet list).
""")

    response = _llm(prompt.format_messages(
        resume=resume_text[:15000],  # safety truncation
        jd=jd_text[:15000],
        sim=sim
    ))
    # We rely on the model to output valid JSON. In production, wrap w/ json repair.
    import json
    try:
        obj = json.loads(response.content)
        overall = int(obj["overall"])
        breakdown = {k:int(v) for k,v in obj["breakdown"].items()}
        suggestions = "\n".join(obj["suggestions"])
    except Exception:
        # fallback if JSON parse fails
        overall = int(round(sim * 100))
        breakdown = {
            "skills_match": overall,
            "experience_alignment": overall,
            "keywords_coverage": overall,
            "seniority_fit": overall,
            "education_alignment": overall
        }
        suggestions = "Improve alignment with JD keywords, highlight relevant experience, and match role-specific tools."

    # clamp 0..100
    overall = max(0, min(100, overall))
    for k in breakdown:
        breakdown[k] = max(0, min(100, breakdown[k]))
    return overall, breakdown, suggestions
