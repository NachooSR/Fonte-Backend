from app.db.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy import Column,ForeignKey,Integer, String,Time

class Store(Base):
    __tablename__ = "stores"
    id_store = Column(Integer,primary_key=True,index=True)
    id_manager= Column(Integer,ForeignKey("users.id_user"),nullable=False)
    id_owner = Column(Integer,ForeignKey("users.id_user"),nullable=False)
    name = Column(String,nullable=False)
    address= Column(String,unique=True,nullable=False)
    opening_time= Column(Time,nullable=False)
    closing_time= Column(Time,nullable=False)

    employees= relationship(
        "User",
        foreign_keys="User.id_store",
        back_populates="store"
    )

    owner = relationship(
        "User",
        foreign_keys=[id_owner],
        back_populates="owner_store"
    )

    manager = relationship(
        "User",
        foreign_keys=[id_manager],
        back_populates= "manager_store"
    )

    maintenances = relationship(
        "Maintenance",
        back_populates="store"
    )

    branch_checklist= relationship(
        "BranchChecklist",
        back_populates="store"
    )

    checklist_records= relationship(
        "ChecklistRecord",
        back_populates="store"
    )

    