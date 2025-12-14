from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class LogroOut(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str] = None
    icono: Optional[str] = Field(default="🏆", description="Emoji del logro")
    tipo: str = Field(default="racha", description="Tipo: racha, total, especial")
    criterio_valor: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
