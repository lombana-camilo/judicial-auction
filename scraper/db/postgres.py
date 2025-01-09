import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config.envs import envs

# Determine the environment
environment = os.getenv("ENVIRONMENT", "local")

# Config for database and SSH
user = envs['postgresql']['user']
password = envs['postgresql']['password']
remote_host = envs['postgresql']['host']
database_name = envs['postgresql']['name']

DATABASE_URL = f"postgresql://{user}:{password}@{remote_host}:{envs['postgresql']['port']}/{database_name}"

# Set up SQLAlchemy engine and session
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
