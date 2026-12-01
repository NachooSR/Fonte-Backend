from sqlalchemy.exc import IntegrityError

from app.db.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password
from dotenv import load_dotenv
import os

load_dotenv()
email_env= os.getenv("INITIAL_OWNER_EMAIL")
password_env= os.getenv("INITIAL_OWNER_PASSWORD")
if not email_env or not password_env:
    raise RuntimeError("Initial owner credentials are missing")


db= SessionLocal()
owner_initial = User(
    id_role=1,
    id_store=None,
    name="admin",
    last_name="adminComplete",
    email=email_env,
    phone_number="12345678",
    hashed_password=hash_password(password_env)
)

db.add(owner_initial)
try:
    db.commit()
except IntegrityError:
    db.rollback()
    raise 
finally:
    db.close()


'''
Esto seria como un bloque de ejemplo de lo que deberia tener la funcion
Los roles los cree directamente en la db los inserte mediante la consola 

def funcion_seed(db: Session= Depends(get_db)):
    //Como no existe el owner inicial lo creo
    aca hago todos los datos aca??? tipo asi

    owner_initial= User(
    name = admin,
    last_name= ...,
    password= hash_password("hola123")
    .....
    )

    Mi duda es si esto debe ser un endpoint o puedo correr este script y dsps lo borro o npo lo subo jamas, o directamente uso una variable de entorno para el usuario de tipo owner que yo cree

'''


