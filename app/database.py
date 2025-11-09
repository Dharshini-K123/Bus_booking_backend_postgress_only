import asyncio
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from app.config import settings
from urllib.parse import quote_plus

# URL-encode username and password to handle special characters
db_user = quote_plus(settings.db_user)
db_password = quote_plus(settings.db_password)

DATABASE_URL = f"postgresql+psycopg2://{db_user}:{db_password}@{settings.db_host}:{settings.db_port}/{settings.db_name}"

# SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


