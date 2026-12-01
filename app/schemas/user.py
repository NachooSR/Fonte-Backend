from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    id_role: int
    id_store: int | None = None
    name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone_number: str = Field(min_length=6, max_length=30)
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_user: int
    id_role: int
    id_store: int | None
    name: str
    last_name: str
    email: EmailStr
    phone_number: str


