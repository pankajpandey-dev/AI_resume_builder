from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from core.config import config

engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(bind = engine)
Base = declarative_base()


