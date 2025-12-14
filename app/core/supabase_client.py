"""
Supabase Client Configuration
Reemplaza el antiguo database.py con SQLAlchemy
"""
from supabase import create_client, Client
from app.core.config import settings
from typing import Optional
from fastapi import HTTPException, status

# Cliente Supabase global
_supabase_client: Optional[Client] = None


def get_supabase_client() -> Client:
    """
    Obtiene o crea el cliente de Supabase.
    Este cliente se usa para todas las operaciones de base de datos.
    """
    global _supabase_client
    
    if _supabase_client is None:
        if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
            raise ValueError(
                "SUPABASE_URL y SUPABASE_KEY deben estar configurados en variables de entorno"
            )
        
        _supabase_client = create_client(
            supabase_url=settings.SUPABASE_URL,
            supabase_key=settings.SUPABASE_KEY
        )
    
    return _supabase_client


def get_supabase_admin_client() -> Client:
    """
    Obtiene un cliente de Supabase con privilegios de service_role.
    Usar SOLO para operaciones administrativas que bypass RLS.
    NUNCA exponer este cliente directamente a usuarios.
    """
    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_ROLE_KEY:
        raise ValueError(
            "SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY deben estar configurados"
        )
    
    return create_client(
        supabase_url=settings.SUPABASE_URL,
        supabase_key=settings.SUPABASE_SERVICE_ROLE_KEY
    )


def get_db():
    """
    Dependency para FastAPI que proporciona el cliente de Supabase.
    Reemplaza la antigua función get_db() que retornaba SQLAlchemy Session.
    
    Uso:
        @app.get("/items")
        def get_items(client: Client = Depends(get_db)):
            response = client.table("items").select("*").execute()
            return response.data
    """
    return get_supabase_client()


async def verify_supabase_connection():
    """
    Verifica que la conexión a Supabase esté funcionando.
    Se puede llamar en el startup de la aplicación.
    """
    try:
        client = get_supabase_client()
        # Intenta hacer una query simple para verificar conexión
        response = client.table("users").select("id", count="exact").limit(0).execute()
        print(f"✅ Conexión exitosa a Supabase. Base de datos lista.")
        return True
    except Exception as e:
        print(f"❌ Error al conectar con Supabase: {str(e)}")
        raise


def handle_supabase_error(error: Exception, operation: str = "operación"):
    """
    Maneja errores de Supabase y los convierte en HTTPException apropiadas.
    
    Args:
        error: Excepción capturada
        operation: Descripción de la operación que falló
    """
    error_message = str(error)
    
    # Errores comunes de Supabase
    if "duplicate key" in error_message.lower():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un registro con esos datos"
        )
    
    if "foreign key" in error_message.lower():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Referencia no encontrada"
        )
    
    if "violates check constraint" in error_message.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Los datos no cumplen las restricciones"
        )
    
    if "not found" in error_message.lower() or "no rows" in error_message.lower():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recurso no encontrado"
        )
    
    # Error genérico
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"Error en {operation}: {error_message}"
    )


# Mantener compatibilidad con código antiguo (opcional, remover eventualmente)
Base = None  # Ya no usamos SQLAlchemy Base
SessionLocal = None  # Ya no usamos SQLAlchemy SessionLocal
