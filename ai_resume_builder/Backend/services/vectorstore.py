import os
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document


CHROMA_DIR = "vector_db"

embedding_model = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))

def get_chroma_collection():
    return Chroma(persist_directory=CHROMA_DIR, embedding_function=embedding_model)

def index_resume(resume_text: str, user_id: int):
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.create_documents([resume_text])
    
    docs = [Document(page_content=chunk.page_content, metadata={"user_id": user_id}) for chunk in chunks]
    db = get_chroma_collection()
    db.add_documents(docs)

def retrieve_similar_resumes(query: str, user_id: int, k=3):
    db = get_chroma_collection()
    docs = db.similarity_search(query, k=k)
    # Filter by user_id (if needed)
    return [doc for doc in docs if doc.metadata.get("user_id") == user_id]
