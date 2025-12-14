from pydantic import BaseModel
from datetime import datetime

class RegistroDiarioBase(BaseModel):
    habito_id: int
    notas_RD: str | None = None
    cumplido_RD: int | bool

class RegistroDiarioResponse(RegistroDiarioBase):
    registro_id: int
    fecha_RD: datetime

    class Config:
        from_attributes = True