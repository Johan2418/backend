from datetime import time, datetime
from typing import Optional, List
from pydantic import BaseModel, Field

class RecordatorioCreate(BaseModel):
    habito_id: int
    hora: time = Field(..., description="Hora del recordatorio (HH:MM:SS)")
    dias_semana: Optional[List[str]] = Field(default=['L','M','X','J','V','S','D'], description="Días activos")
    activo: bool = Field(default=True, description="Si el recordatorio está activo")
    mensaje: Optional[str] = Field(default=None, description="Mensaje personalizado")

class RecordatorioUpdate(BaseModel):
    hora: Optional[time] = None
    dias_semana: Optional[List[str]] = None
    activo: Optional[bool] = None
    mensaje: Optional[str] = None

class RecordatorioOut(BaseModel):
    id: int
    habito_id: int
    hora: time
    dias_semana: Optional[List[str]] = None
    activo: bool
    mensaje: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
