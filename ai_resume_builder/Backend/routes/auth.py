from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from core.database import SessionLocal
from core.security import create_access_token,hash_password,verify_password
from schemas.auth import  UserCreate,UserLogin,TokenResponse
from models.user import User

auth_router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@auth_router.post("/register",response_model=TokenResponse)
def register(user:UserCreate,db:Session=Depends(get_db)):
    existing= db.query(User).filter(User.email==user.email).first()
    if existing:
        raise HTTPException(status_code=400,detail="Email already register")
    
    hashed = hash_password(user.password)
    new_user = User(email=user.email,username= user.username,hashed_password = hashed)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token({"sub": new_user.email})
    return {"access_token":token}

@auth_router.post("/login",response_model=TokenResponse)
def login(credentials: UserLogin, db:Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not  verify_password(credentials.password,user.hashed_password):
        raise HTTPException(status_code=401,details="Invalid Credentials")
    
    token = create_access_token({"sub":user.email})
    return {"access_token":token}
