from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. The Connection
DATABASE_URL = "postgresql://user:password@db:5432/logs_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. The State Tracker Blueprint
class EmailTask(Base):
    __tablename__ = "email_tasks"

    id = Column(Integer, primary_key=True, index=True)
    recipient = Column(String, nullable=False)
    message = Column(String, nullable=False)
    
    # This is the secret sauce for Level 2: State Tracking
    status = Column(String, default="PENDING")