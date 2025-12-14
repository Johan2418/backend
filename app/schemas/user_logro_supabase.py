from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class UserLogroCreate(BaseModel):
    logro_id: int
    habito_id: Optional[int] = Field(default=None, description="Hábito relacionado si aplica")

class UserLogroOut(BaseModel):
    id: int
    user_id: str  # UUID en Supabase
    logro_id: int
    fecha_obtencion: datetime
    habito_id: Optional[int] = None

    class Config:
        from_attributes = True
