from passlib.context import CryptContext
from jose import jwt
from datetime import datetime,timedelta
from core.config import config

pwd_context = CryptContext(schemes=["bcrypt"],deprecated="auto")

def hash_password(password:str):
    return pwd_context.hash(password)

def verify_password(plain,hashed):
    return pwd_context.verify(plain,hashed)

def create_access_token(data:dict,expires_delta=timedelta(days=1)):
    to_encode =data.copy()
    expire= datetime.utcnow()+ expires_delta
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,config.JWT_SECRET,algorithm=config.JWT_ALGO)