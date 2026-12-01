from sqlalchemy import Column,ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.db.database import Base

class Role (Base):
    __tablename__ = "roles"
    id_role = Column(Integer,primary_key=True)
    name= Column(String,unique=True,nullable=False)

    users= relationship("User", back_populates="role")