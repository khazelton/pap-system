from sqlalchemy import Column, Integer, String, Date, JSON, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class PolicyModel(Base):
    __tablename__ = "policies"
    id = Column(String, primary_key=True, index=True)
    version = Column(Integer, nullable=False)
    effective_date = Column(Date, nullable=False)
    metadata = Column(JSON, nullable=False)
    rules = Column(JSON, nullable=False)

def init_db():
    Base.metadata.create_all(bind=engine)
