import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    PROJECT_NAME = os.getenv('PROJECT_NAME')
    DATABASE_URL = os.getenv('DATABASE_URL')
    JWT_SECRET = os.getenv('JWT_SECRET')
    JWT_ALGO = os.getenv('JWT_ALGO')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    

config = Config()


