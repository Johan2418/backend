from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.core.database import Base


class RegistroDiario(Base):
    __tablename__ = "registros_diarios"

    registro_id = Column(Integer, primary_key=True, index=True)
    habito_id = Column(Integer, ForeignKey("habitos.habito_id", ondelete="CASCADE"), nullable=False)
    fecha_RD = Column(DateTime(timezone=True), server_default=func.now())
    cumplido_RD = Column(Boolean, default=False)
    notas_RD = Column(String, nullable=True)

    habito = relationship("Habito", back_populates="registros_diarios")