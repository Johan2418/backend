from pydantic import BaseModel
from datetime import datetime

class RachaBase(BaseModel):
    habito_id: int

class RachaResponse(RachaBase):
    racha_id: int
    inicio_racha: datetime
    fin_racha: datetime | None
    dias_consecutivos: int

    class Config:
        from_attributes = True