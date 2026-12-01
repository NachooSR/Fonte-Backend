from sqlalchemy import Column, Integer, String,ForeignKey, Date
from sqlalchemy.orm import relationship
from app.db.database import Base

class Maintenance(Base):
    __tablename__= "maintenances"
    id_maintenance= Column(Integer,primary_key=True)
    id_store= Column(Integer,ForeignKey("stores.id_store"),nullable=False)
    id_task= Column(Integer,ForeignKey("tasks.id_task"),nullable=False)
    day_frequency= Column(Integer,nullable=False)
    last_time= Column(Date)
    

    store = relationship(
        "Store",
        foreign_keys=[id_store],
        back_populates="maintenances"
    )
    task = relationship(
        "Task",
        foreign_keys=[id_task],
        back_populates="maintenance"
    )

    maintenance_record= relationship(
        "MaintenanceRecord",
        back_populates="maintenance"
    )