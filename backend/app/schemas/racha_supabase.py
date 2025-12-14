from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field

class RachaCreate(BaseModel):
    habito_id: int
    dias_consecutivos: int = Field(default=1, description="Días consecutivos iniciales")
    fecha_inicio: Optional[date] = Field(default=None, description="Inicio de la racha")
    activa: bool = Field(default=True, description="Si la racha está activa")

class RachaUpdate(BaseModel):
    dias_consecutivos: Optional[int] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    activa: Optional[bool] = None

class RachaOut(BaseModel):
    id: int
    habito_id: int
    dias_consecutivos: int
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    activa: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
