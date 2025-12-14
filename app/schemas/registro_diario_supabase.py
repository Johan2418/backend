from datetime import date, datetime
from typing import Optional, Union
from pydantic import BaseModel, Field, field_validator

class RegistroDiarioCreate(BaseModel):
    habito_id: int
    fecha: Optional[date] = Field(default=None, description="Fecha del registro; por defecto hoy")
    completado: bool = Field(default=False, description="Si el hábito se completó en esta fecha")
    notas: Optional[str] = Field(default=None, description="Notas opcionales del día")
    
    @field_validator('fecha', mode='before')
    @classmethod
    def parse_fecha(cls, v):
        """Convierte string a date si es necesario"""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return datetime.strptime(v, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError(f"Fecha inválida: {v}. Formato esperado: YYYY-MM-DD")
        if isinstance(v, date):
            return v
        if isinstance(v, datetime):
            return v.date()
        raise ValueError(f"Tipo de fecha no soportado: {type(v)}")

class RegistroDiarioUpdate(BaseModel):
    fecha: Optional[date] = None
    completado: Optional[bool] = None
    notas: Optional[str] = None
    
    @field_validator('fecha', mode='before')
    @classmethod
    def parse_fecha(cls, v):
        """Convierte string a date si es necesario"""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return datetime.strptime(v, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError(f"Fecha inválida: {v}. Formato esperado: YYYY-MM-DD")
        if isinstance(v, date):
            return v
        if isinstance(v, datetime):
            return v.date()
        raise ValueError(f"Tipo de fecha no soportado: {type(v)}")

class RegistroDiarioOut(BaseModel):
    id: int
    habito_id: int
    fecha: date
    completado: bool
    notas: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
