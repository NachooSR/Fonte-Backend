from fastapi import APIRouter
from sqlalchemy import text
from app.dependencies.database import get_db
from fastapi import Depends
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import select
from ...models.role import Role
from app.schemas.role import RoleResponse


router = APIRouter(
    prefix="/roles"
)

@router.get("/",response_model= list[RoleResponse])
def read_roles(db: Session = Depends(get_db)):
    stmt= select(Role)
    result= db.scalars(stmt).all()
    return result
    
