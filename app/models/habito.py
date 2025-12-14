from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.core.database import Base


class Habito(Base):
    __tablename__ = "habitos"

    habito_id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("users.usuario_id"), nullable=False)
    nombre_H = Column(String, nullable=False)
    descripcion_H = Column(String, nullable=True)
    categoria_H = Column(String, nullable=True)
    objetivo_diario_H = Column(Integer, nullable=False)
    hora_preferencia_H = Column(String, nullable=True)
    icono = Column(String, nullable=True)
    color = Column(String, nullable=True)
    dias_repeticion = Column(String, nullable=True)  # JSON or CSV of selected days
    recordatorio_activo = Column(Boolean, default=False)
    momento_dia = Column(String, nullable=True)
    fecha_creacion_H = Column(DateTime(timezone=True), server_default=func.now())
    activo_H = Column(Boolean, default=True)

    # Relaciones corregidas
    usuario = relationship("User", back_populates="habitos")
    rachas = relationship("Racha", back_populates="habito", cascade="all, delete-orphan")
    recordatorios = relationship("Recordatorio", back_populates="habito", cascade="all, delete-orphan")
    registros_diarios = relationship("RegistroDiario", back_populates="habito", cascade="all, delete-orphan")