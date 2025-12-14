from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
import json

app = FastAPI(title="API Test - Backend", version="1.0.0")

# Middleware para debug
@app.middleware("http")
async def log_requests(request, call_next):
    print(f"📥 {request.method} {request.url}")
    response = await call_next(request)
    print(f"📤 {response.status_code}")
    return response

# Configurar CORS para el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security scheme
security = HTTPBearer()

# Modelos Pydantic
class User(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool = True

class UserCreate(BaseModel):
    name: str
    email: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: User

# Datos de prueba
fake_users = [
    {"id": 1, "name": "Admin Usuario", "email": "admin@example.com", "is_active": True},
    {"id": 2, "name": "Juan Pérez", "email": "juan@example.com", "is_active": True},
    {"id": 3, "name": "María García", "email": "maria@example.com", "is_active": True},
    {"id": 4, "name": "Carlos López", "email": "carlos@example.com", "is_active": False},
    {"id": 5, "name": "Ana Martínez", "email": "ana@example.com", "is_active": True},
]

fake_credentials = {
    "admin@example.com": "admin123",
    "juan@example.com": "password123",
    "maria@example.com": "password123"
}

# Token simple para pruebas
FAKE_TOKEN = "fake-jwt-token-for-testing"

# Funciones auxiliares
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.credentials != FAKE_TOKEN:
        raise HTTPException(status_code=401, detail="Token inválido")
    return credentials.credentials

def get_user_by_email(email: str):
    for user in fake_users:
        if user["email"] == email:
            return user
    return None

# Rutas de autenticación
@app.post("/api/v1/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    print(f"🔐 Login attempt for: {login_data.email}")
    
    # Verificar credenciales
    if login_data.email not in fake_credentials:
        print(f"❌ Email not found: {login_data.email}")
        raise HTTPException(status_code=401, detail="Email no encontrado")
    
    if fake_credentials[login_data.email] != login_data.password:
        print(f"❌ Wrong password for: {login_data.email}")
        raise HTTPException(status_code=401, detail="Contraseña incorrecta")
    
    # Obtener usuario
    user = get_user_by_email(login_data.email)
    if not user:
        print(f"❌ User not found: {login_data.email}")
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    print(f"✅ Login successful for: {user['name']}")
    return LoginResponse(
        access_token=FAKE_TOKEN,
        token_type="bearer",
        user=User(**user)
    )

@app.get("/api/v1/auth/me", response_model=User)
async def get_current_user(token: str = Depends(verify_token)):
    # Para simplificar, devolvemos el admin
    admin_user = get_user_by_email("admin@example.com")
    return User(**admin_user)

# Rutas de usuarios
@app.get("/api/v1/users/", response_model=List[User])
async def get_users(token: str = Depends(verify_token)):
    return [User(**user) for user in fake_users]

@app.get("/api/v1/users/{user_id}", response_model=User)
async def get_user(user_id: int, token: str = Depends(verify_token)):
    for user in fake_users:
        if user["id"] == user_id:
            return User(**user)
    raise HTTPException(status_code=404, detail="Usuario no encontrado")

@app.post("/api/v1/users/", response_model=User)
async def create_user(user_data: UserCreate, token: str = Depends(verify_token)):
    # Generar nuevo ID
    new_id = max([user["id"] for user in fake_users]) + 1
    
    new_user = {
        "id": new_id,
        "name": user_data.name,
        "email": user_data.email,
        "is_active": True
    }
    
    fake_users.append(new_user)
    return User(**new_user)

@app.put("/api/v1/users/{user_id}", response_model=User)
async def update_user(user_id: int, user_data: UserUpdate, token: str = Depends(verify_token)):
    for i, user in enumerate(fake_users):
        if user["id"] == user_id:
            if user_data.name is not None:
                fake_users[i]["name"] = user_data.name
            if user_data.email is not None:
                fake_users[i]["email"] = user_data.email
            if user_data.is_active is not None:
                fake_users[i]["is_active"] = user_data.is_active
            
            return User(**fake_users[i])
    
    raise HTTPException(status_code=404, detail="Usuario no encontrado")

@app.delete("/api/v1/users/{user_id}")
async def delete_user(user_id: int, token: str = Depends(verify_token)):
    for i, user in enumerate(fake_users):
        if user["id"] == user_id:
            deleted_user = fake_users.pop(i)
            return {"message": f"Usuario {deleted_user['name']} eliminado correctamente"}
    
    raise HTTPException(status_code=404, detail="Usuario no encontrado")

# Rutas de información
@app.get("/")
async def root():
    return {
        "message": "🚀 API Test Backend funcionando!",
        "version": "1.0.0",
        "frontend_url": "http://localhost:3000",
        "docs": "http://localhost:8000/docs",
        "test_credentials": {
            "email": "admin@example.com",
            "password": "admin123"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "users_count": len(fake_users),
        "available_endpoints": [
            "POST /api/v1/auth/login",
            "GET /api/v1/auth/me",
            "GET /api/v1/users/",
            "POST /api/v1/users/",
            "PUT /api/v1/users/{id}",
            "DELETE /api/v1/users/{id}"
        ]
    }

@app.get("/test-connection")
async def test_connection():
    return {
        "message": "✅ Conexión exitosa con el backend!",
        "cors_enabled": True,
        "frontend_should_connect": True,
        "sample_user": fake_users[0] if fake_users else None
    }

@app.get("/api/v1/test-connection")
async def test_connection_v1():
    return {
        "message": "✅ Conexión exitosa con el backend (API v1)!",
        "cors_enabled": True,
        "frontend_should_connect": True,
        "sample_user": fake_users[0] if fake_users else None
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Iniciando servidor de prueba...")
    print("📱 Frontend: http://localhost:3000")
    print("🌐 Backend: http://localhost:8000")
    print("📖 Docs: http://localhost:8000/docs")
    print("🔑 Login de prueba: admin@example.com / admin123")
    
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)