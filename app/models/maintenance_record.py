from sqlalchemy import Column,ForeignKey,Integer,Date,Text
from sqlalchemy.orm import relationship
from app.db.database import Base

class MaintenanceRecord (Base):
    __tablename__ = "maintenance_records"
    id_maintenance_record= Column(Integer,primary_key=True)
    id_maintenance= Column(Integer,ForeignKey("maintenances.id_maintenance"),nullable=False)
    id_user= Column(Integer,ForeignKey("users.id_user"),nullable=False)
    date= Column(Date,nullable=False)
    observation= Column(Text,nullable=True)

    maintenance= relationship(
        "Maintenance",
        back_populates="maintenance_record"
    )
    user= relationship(
        "User",
        back_populates="maintenance_record"
    )