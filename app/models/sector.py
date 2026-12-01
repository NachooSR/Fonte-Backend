from sqlalchemy import Column,ForeignKey, String,Integer
from sqlalchemy.orm import relationship
from app.db.database import Base

class Sector(Base):
    __tablename__ = "sectors"
    id_sector = Column(Integer,primary_key=True)
    name = Column(String,nullable=False)

    tasks= relationship("Task",back_populates="sector")
