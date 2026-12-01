from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.role import Role
from app.models.store import Store
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.services.user_permissions import can_create_role, manager_can_assign_store


router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me",response_model=UserResponse, status_code= status.HTTP_200_OK)
def get_my_user(
    db:Session= Depends(get_db),
    current_user:User = Depends(get_current_user)
    
):
    return current_user

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_role = db.get(Role, user_data.id_role)
    if target_role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )

    if not can_create_role(current_user.role.name, target_role.name):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to create a user with this role",
        )

    if current_user.role.name.lower() == "owner":
        if user_data.id_store is not None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Managers are assigned to stores through the store configuration",
            )

    if current_user.role.name.lower() == "manager":
        managed_store_ids = set(
            db.scalars(
                select(Store.id_store).where(Store.id_manager == current_user.id_user)
            ).all()
        )
        if not manager_can_assign_store(user_data.id_store, managed_store_ids):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to assign users to this store",
            )

    existing_user = db.scalar(
        select(User).where(
            or_(
                User.email == str(user_data.email),
                User.phone_number == user_data.phone_number,
            )
        )
    )
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or phone number already registered",
        )

    new_user = User(
        id_role=user_data.id_role,
        id_store=user_data.id_store,
        name=user_data.name,
        last_name=user_data.last_name,
        email=str(user_data.email),
        phone_number=user_data.phone_number,
        hashed_password=hash_password(user_data.password),
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User could not be created because its data conflicts with existing data",
        )

    db.refresh(new_user)
    return new_user

@router.get("/{id_user}", response_model=UserResponse,status_code=status.HTTP_200_OK)
def get_user(id_user: int, db: Session= Depends(get_db)):
    stmt = select(User).where(User.id_user== id_user)
    user = db.scalars(stmt).one_or_none()

    if user is None:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.get("/",response_model=list [UserResponse],status_code=status.HTTP_200_OK)
def get_users(db: Session= Depends(get_db)):

    stmt= select(User)
    users= db.scalars(stmt).all()
    
    return users




