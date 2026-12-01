from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os
from sqlalchemy import create_engine,text
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base

load_dotenv()

db_name= os.getenv("DB_NAME")
db_port= os.getenv("DB_PORT")
db_host= os.getenv("DB_HOST")
db_user= os.getenv("DB_USER")
db_password= os.getenv("DB_PASSWORD")

url_object = URL.create(
    drivername="postgresql+psycopg",
    username=db_user,
    password=db_password,
    database=db_name,
    host=db_host,
    port=db_port
)

engine= create_engine(url_object)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Los modelos van a heredar de Base, lo que significa que van a ser tablas
Base= declarative_base()