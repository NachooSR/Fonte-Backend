from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.database import Base


class TaskEvidence(Base):
    __tablename__ = "task_evidences"

    id_task_evidence = Column(Integer, primary_key=True)
    id_task_status = Column(
        Integer,
        ForeignKey("task_statuses.id_task_status"),
        nullable=False,
    )
    storage_key = Column(String, unique=True, nullable=False)
    original_filename = Column(String, nullable=True)
    content_type = Column(String, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    task_status = relationship(
        "TaskStatus",
        back_populates="evidences",
    )
