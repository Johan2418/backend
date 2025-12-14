from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserBase(BaseModel):
    nombre_U: str
    email_U: EmailStr

class UserCreate(UserBase):
    contrasenia: str

class UserResponse(UserBase):
    usuario_id: int
    fecha_registro_U: datetime

    class Config:
        from_attributes = True