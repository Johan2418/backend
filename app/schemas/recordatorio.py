from pydantic import BaseModel
from datetime import time, date

class RecordatorioBase(BaseModel):
    habito_id: int
    hora_R: time
    mensaje_R: str
    activo_R: bool = True 

class RecordatorioResponse(RecordatorioBase):
    recordatorio_id: int
    fecha_ultimo_envio: date | None

    class Config:
        from_attributes = True
