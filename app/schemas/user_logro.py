from pydantic import BaseModel
from datetime import datetime

class UserLogroBase(BaseModel):
    usuario_id: int
    logro_id: int

class UserLogroResponse(UserLogroBase):
    usuario_logro_id: int
    fecha_obtenido: datetime

    class Config:
        from_attributes = True