from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.core.database import Base


class UserLogro(Base):
    __tablename__ = "user_logro"

    usuario_logro_id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("users.usuario_id"), nullable=False)
    logro_id = Column(Integer, ForeignKey("logros.logro_id"), nullable=False)
    fecha_obtenido = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="user_logros")
    logro = relationship("Logro", back_populates="user_logros")
