from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.core.database import Base


class Logro(Base):
    __tablename__ = "logros"

    logro_id = Column(Integer, primary_key=True, index=True)
    nombre_L = Column(String, nullable=False)
    descripcion_L = Column(String, nullable=True)
    criterio_L = Column(String, nullable=False)
    icono_L = Column(String, nullable=True)

    user_logros = relationship("UserLogro", back_populates="logro")

