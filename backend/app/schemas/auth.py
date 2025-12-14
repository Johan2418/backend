from pydantic import BaseModel, EmailStr, Field

class LoginRequest(BaseModel):
    email: EmailStr
    contrasenia: str


class RegisterRequest(BaseModel):
    email: EmailStr
    contrasenia: str = Field(..., min_length=6)
    nombre: str = Field(..., min_length=2, max_length=100)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    user: dict | None = None


class TokenData(BaseModel):
    email: EmailStr | None = None
