from sqlalchemy import Column,ForeignKey,Integer,Date,Enum
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum

class RecordEnum(enum.Enum):

    DAILY = "daily"
    CLOSE = "close"

class ChecklistRecord(Base):
    __tablename__ = "checklist_records"
    id_checklist_record= Column(Integer,primary_key=True)
    id_store= Column(Integer,ForeignKey("stores.id_store"),nullable=False)
    percentage= Column(Integer,nullable=False)
    date_register= Column(Date,nullable=False)
    type_checklist= Column(Enum(RecordEnum),nullable=False)

    store= relationship(
        "Store",
        foreign_keys=[id_store],
        back_populates="checklist_records"
    )

    task_status= relationship(
        "TaskStatus",
        foreign_keys= "TaskStatus.id_checklist_record",
        back_populates="checklist_record"
    )
