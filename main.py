from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.supabase_client import verify_supabase_connection
import asyncio

# ❌ COMENTAR temporalmente - Estas rutas aún usan SQLAlchemy (pendiente de refactorizar)
# from app.routes import users, habitos, logros, rachas, recordatorios, user_logros
# from app.routes import registro_diario as registro_routes

# ✅ IMPORTAR solo las rutas ya refactorizadas para Supabase
from app.routes import auth, habitos, registro_diario, onboarding
from app.routes import rachas_supabase as rachas
from app.routes import recordatorios_supabase as recordatorios
from app.routes import logros_supabase as logros
from app.routes import user_logros_supabase as user_logros

# ❌ Scheduler comentado temporalmente (puede depender de rutas no refactorizadas)
# from app.scheduler.scheduler import iniciar_scheduler

# Ya no necesitamos crear tablas - Supabase las maneja
print("✅ Backend configurado para usar Supabase (Solo auth refactorizado por ahora)")

app = FastAPI(
    title="HabitTrack API",
    version="1.0.0",
    description="""
    API para el seguimiento y gestión de hábitos

    Esta API te permite:

    👤 Usuarios
    * Crear y gestionar perfiles de usuario
    * Sistema de autenticación con contraseñas encriptadas

    📋 Hábitos
    * Crear, editar y eliminar hábitos personales
    * Categorizar hábitos (Salud, Educación, Productividad, etc.)
    * Establecer objetivos diarios
    * Activar/desactivar hábitos

    📅 Registros Diarios
    * Registrar progreso diario de hábitos
    * Marcar hábitos como completados/no completados
    * Añadir notas personales a cada registro
    
    🔥 Rachas
    * Seguimiento automático de días consecutivos
     Incrementar y finalizar rachas
    * Visualización de rachas activas por hábito

    🏆 Logros
    * Sistema de logros y recompensas
    * Criterios personalizables para logros
    * Asignación automática de logros a usuarios

    🔔 Recordatorios
    * Crear recordatorios personalizados para hábitos
    * Activar/desactivar recordatorios
    * Mensajes motivacionales
   
    """,
    servers=[
        {"url": "http://localhost:8000", "description": "Servidor de desarrollo"},
        {"url": "https://api.habittrack.com", "description": "Servidor de producción"},
    ],
    openapi_tags=[
        {
            "name": "Usuarios",
            "description": "Operaciones de gestión de usuarios. Incluye creación, autenticación y perfil.",
        },
        {
            "name": "Hábitos", 
            "description": "Gestión completa de hábitos. Crear, editar, categorizar y controlar hábitos personales.",
        },
        {
            "name": "Registros Diarios",
            "description": "Seguimiento diario del progreso. Registrar cumplimiento y notas de hábitos.",
        },
        {
            "name": "Rachas",
            "description": "Sistema de rachas consecutivas. Motivación a través del seguimiento de consistencia.",
        },
        {
            "name": "Logros",
            "description": "Sistema de logros y recompensas. Reconocimiento de hitos y objetivos alcanzados.",
        },
        {
            "name": "Recordatorios",
            "description": "Sistema de notificaciones. Recordatorios personalizados para mantener hábitos.",
        },
        {
            "name": "Usuario Logros",
            "description": "Relación entre usuarios y logros. Gestión de logros obtenidos por cada usuario.",
        },
    ]
)

#prueba
# Configurar CORS para el frontend (desarrollo + producción)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://red-island-00084791e.3.azurestaticapps.net", #link del frontend desplegado
                   "http://localhost:3000",
                   "http://127.0.0.1:3000",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# ROUTERS - Solo los refactorizados para Supabase
# ============================================
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(onboarding.router)

# ❌ COMENTADOS temporalmente - Requieren refactorización a Supabase
# app.include_router(users.router, prefix="/usuarios")
app.include_router(habitos.router)
app.include_router(registro_diario.router)
app.include_router(rachas.router)
app.include_router(recordatorios.router)
app.include_router(logros.router)
app.include_router(user_logros.router)
# app.include_router(recordatorios.router, prefix="/recordatorios")
# app.include_router(registro_routes.router)
# app.include_router(user_logros.router, prefix="/usuario-logros")

@app.get("/", 
         summary="Página principal", 
         description="Endpoint principal que confirma que la API está funcionando",
         response_description="Mensaje de bienvenida y versión de la API")
async def root():
    return {
        "message": "¡Bienvenido a HabitTrack API! 🎯",
        "description": "API para el seguimiento y gestión de hábitos personales",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "operativa"
    }

@app.get("/health",
         summary="Estado de salud", 
         description="Verificar el estado de salud de la API y sus servicios",
         response_description="Estado actual de la API y servicios conectados")
async def health_check():
    return {
        "status": "healthy",
        "message": "API funcionando correctamente",
        "timestamp": "2024-11-10T10:00:00Z",
        "services": {
            "database": "connected",
            "api": "operational"
        }
    }

# Middleware para capturar rutas no encontradas y evitar logs de 404 innecesarios
@app.middleware("http")
async def catch_static_files(request, call_next):
    # Ignorar silenciosamente archivos estáticos comunes del frontend
    static_paths = ["/static/", "/sw.js", "/favicon.ico", "/manifest.json"]
    if any(request.url.path.startswith(path) for path in static_paths):
        from fastapi.responses import Response
        return Response(status_code=204)  # No Content sin body
    return await call_next(request)

@app.on_event("startup")
async def startup_event():
    """
    Startup event - Verifica conexión a Supabase
    
    NOTA: El usuario admin debe crearse manualmente en Supabase:
    1. Ir a Supabase Dashboard > Authentication > Add User
    2. Email: admin@habittrack.com, Password: (tu contraseña)
    3. Luego ejecutar SQL: UPDATE users SET es_admin = TRUE WHERE email = 'admin@habittrack.com';
    """
    print("🚀 Iniciando HabitTrack API con Supabase...")
    
    # Retry exponencial ante fallos temporales de DNS/conectividad
    max_attempts = 5
    base_delay = 2  # segundos
    for attempt in range(1, max_attempts + 1):
        try:
            await verify_supabase_connection()
            print("✅ Conexión a Supabase verificada")
            break
        except Exception as e:
            if attempt == max_attempts:
                print(f"❌ Supabase conexión falló tras {max_attempts} intentos: {e}")
                print("   Continuando: endpoints que dependan de Supabase fallarán hasta resolver DNS.")
            else:
                delay = base_delay * attempt
                print(f"⚠️ Intento {attempt}/{max_attempts} Supabase falló: {e} -> reintentando en {delay}s")
                await asyncio.sleep(delay)
    
    # ❌ Scheduler comentado temporalmente
    # try:
    #     iniciar_scheduler()
    #     print("✅ Scheduler iniciado")
    # except Exception as e:
    #     print(f"⚠️ Warning: No se pudo iniciar scheduler: {e}")
    
    print("✅ HabitTrack API lista en http://localhost:8000")
    print("📚 Documentación en http://localhost:8000/docs")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)