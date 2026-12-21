from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
from sqlalchemy.orm import sessionmaker, declarative_base
load_dotenv()

dburl = os.getenv("DATABASE_URL")
engine=create_engine(dburl)
session=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()
def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()