from sqlalchemy import Column, Integer, String, Boolean,Date, Time, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.core.database import Base


class Recordatorio(Base):
    __tablename__ = "recordatorios"

    recordatorio_id = Column(Integer, primary_key=True, index=True)
    habito_id = Column(Integer, ForeignKey("habitos.habito_id", ondelete="CASCADE"), nullable=False)
    hora_R = Column(Time, nullable=False)
    mensaje_R = Column(String, nullable=False)
    activo_R = Column(Boolean, default=True)
    fecha_ultimo_envio = Column(Date, nullable=True)

    habito = relationship("Habito", back_populates="recordatorios")