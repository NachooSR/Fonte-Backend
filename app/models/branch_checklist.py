from sqlalchemy import Column,ForeignKey,Integer,Date,Enum
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum

class ChecklistEnum(enum.Enum):
    DAILY = "daily"
    CLOSE= "close"

class BranchChecklist(Base):
    __tablename__ = "branch_checklists"
    id_branch_checklist= Column(Integer,primary_key=True)
    id_store= Column(Integer,ForeignKey("stores.id_store"),nullable=False)
    id_task= Column(Integer,ForeignKey("tasks.id_task"),nullable=False)
    type_checklist= Column(Enum(ChecklistEnum),nullable=False)

    store= relationship(
        "Store",
        back_populates="branch_checklist"
    )

    task= relationship(
        "Task",
        back_populates="branch_checklist"
    )