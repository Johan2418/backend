from pydantic import BaseModel
from datetime import datetime

class LogroBase(BaseModel):
    nombre_L: str
    descripcion_L: str | None = None
    criterio_L: str
    icono_L: str | None = None

class LogroResponse(LogroBase):
    logro_id: int

    class Config:
        from_attributes = True