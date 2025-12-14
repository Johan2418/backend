from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.core.database import Base

class Racha(Base):
    __tablename__ = "rachas"

    racha_id = Column(Integer, primary_key=True, index=True)
    habito_id = Column(Integer, ForeignKey("habitos.habito_id", ondelete="CASCADE"), nullable=False)
    inicio_racha = Column(DateTime(timezone=True), server_default=func.now())
    fin_racha = Column(DateTime(timezone=True), nullable=True)
    dias_consecutivos = Column(Integer, default=0)

    habito = relationship("Habito", back_populates="rachas")