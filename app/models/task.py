from sqlalchemy import Column,Integer,String,ForeignKey,Enum,Boolean
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum

class TaskType(enum.Enum):
    DAILY= "daily"
    CLOSE= "close"
    MAINTENANCE= "maintenance"

class Task(Base):
    __tablename__ = "tasks"
    id_task= Column(Integer,primary_key=True)
    id_sector= Column(Integer,ForeignKey("sectors.id_sector"),nullable=False)
    name= Column(String,nullable=False)
    type= Column(Enum(TaskType),nullable=False)
    photo_required= Column(Boolean,nullable=False)

    sector= relationship(
        "Sector",
        back_populates="tasks"
    )

    maintenance= relationship(
        "Maintenance",
        back_populates="task"
    )

    task_status= relationship(
        "TaskStatus",
        back_populates="task"
    )

    branch_checklist= relationship(
        "BranchChecklist",
        back_populates="task"
    )