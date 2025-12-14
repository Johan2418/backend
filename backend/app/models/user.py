from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    usuario_id = Column(Integer, primary_key=True, index=True)
    nombre_U = Column(String, nullable=False)
    email_U = Column(String, unique=True, index=True, nullable=False)
    contrasenia_U = Column(String, nullable=False)
    fecha_registro_U = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones corregidas
    user_logros = relationship("UserLogro", back_populates="user")
    habitos = relationship("Habito", back_populates="usuario")

