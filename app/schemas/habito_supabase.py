from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime

class HabitoCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    frecuencia: str = Field(default="diario", pattern="^(diario|semanal|mensual)$")
    objetivo_dias: int = 30
    color: Optional[str] = "#3B82F6"
    icono: Optional[str] = "⭐"

class HabitoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    frecuencia: Optional[str] = Field(default=None, pattern="^(diario|semanal|mensual)$")
    objetivo_dias: Optional[int] = None
    color: Optional[str] = None
    icono: Optional[str] = None
    activo: Optional[bool] = None
    fecha_fin: Optional[date] = None
    dias_repeticion: Optional[list[str]] = None
    momento_dia: Optional[str] = None
    recordatorio_activo: Optional[bool] = None
    objetivo_duracion: Optional[str] = None
    objetivo_repeticiones: Optional[int] = None

class HabitoOut(BaseModel):
    id: int  # SERIAL en PostgreSQL retorna int, no UUID
    user_id: str  # UUID de users
    nombre: str
    descripcion: Optional[str]
    frecuencia: str
    objetivo_dias: int
    color: str
    icono: str
    activo: bool
    fecha_inicio: date
    fecha_fin: Optional[date]
    dias_repeticion: Optional[list[str]] = None
    momento_dia: Optional[str] = None
    recordatorio_activo: Optional[bool] = False
    objetivo_duracion: Optional[str] = None
    objetivo_repeticiones: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
