from sqlalchemy import Column, ForeignKey, Integer,Enum,Text
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum

class StatusEnum(enum.Enum):
    DONE= "done"
    PENDING = "pending"
    IN_REVIEW= "in_review"

class TaskStatus(Base):
    __tablename__= "task_statuses"
    id_task_status= Column(Integer,primary_key=True)
    id_checklist_record= Column(Integer,ForeignKey("checklist_records.id_checklist_record"),nullable=False)
    id_task= Column(Integer,ForeignKey("tasks.id_task"),nullable=False)
    id_user= Column(Integer,ForeignKey("users.id_user"),nullable=True)
    status= Column(Enum(StatusEnum),nullable=False)
    observation= Column(Text,nullable=True)

    checklist_record= relationship(
        "ChecklistRecord",
        foreign_keys=[id_checklist_record],
        back_populates= "task_status"
    )
    task = relationship(
        "Task",
        foreign_keys=[id_task],
        back_populates="task_status"
    )
    user= relationship(
        "User",
        foreign_keys=[id_user],
        back_populates= "task_status"
    )

    evidences = relationship(
        "TaskEvidence",
        back_populates="task_status"
    )

