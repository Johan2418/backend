import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Configuración básica
    PROJECT_NAME: str = "FastAPI Backend"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Configuración de CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",  # React development server
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]
    
    # Configuración de Supabase
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    
    # Configuración de autenticación (Supabase Auth)
    # Ya no necesitamos SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM
    # Supabase maneja la autenticación JWT automáticamente
    
    class Config:
        env_file = ".env"

settings = Settings()