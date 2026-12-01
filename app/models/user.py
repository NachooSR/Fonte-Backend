from sqlalchemy.orm import relationship
from sqlalchemy import Column, ForeignKey,Integer,String
from app.db.database import Base

class User (Base):
    __tablename__ = "users"
    id_user = Column(Integer,primary_key=True)
    id_role = Column(Integer,ForeignKey("roles.id_role"),nullable=False)
    id_store = Column(Integer,ForeignKey("stores.id_store"),nullable=True)
    name = Column(String,nullable=False)
    last_name = Column(String,nullable=False)
    email= Column(String,unique=True,nullable=False)
    #Phone string, numero muy grande que no se va operar matematicamente
    phone_number = Column(String,unique=True,nullable=False)
    hashed_password= Column(String,nullable=False)

    store = relationship(
        "Store",
        foreign_keys=[id_store],back_populates="employees"
    )
    
    owner_store= relationship(
        "Store",
        foreign_keys="Store.id_owner",
        back_populates="owner"
    )

    manager_store= relationship(
        "Store",
        foreign_keys="Store.id_manager",
        back_populates="manager"
    )

    role = relationship(
        "Role",
        back_populates="users"
    )

    task_status= relationship(
        "TaskStatus",
         back_populates= "user"
    )

    maintenance_record= relationship(
        "MaintenanceRecord",
        back_populates="user"
    )
    