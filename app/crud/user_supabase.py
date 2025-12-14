"""
CRUD operations for Users with Supabase
Refactored from SQLAlchemy to Supabase client
"""
from supabase import Client
from typing import List, Optional, Dict, Any
from app.schemas.user import UserCreate, UserUpdate
from app.core.supabase_client import handle_supabase_error


def obtener_usuario(client: Client, id_usuario: str) -> Optional[Dict[str, Any]]:
    """Obtiene un usuario por su ID (UUID)"""
    try:
        response = client.table("users").select("*").eq("id", id_usuario).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "obtener usuario")


def obtener_usuario_por_email(client: Client, email: str) -> Optional[Dict[str, Any]]:
    """Obtiene un usuario por su email"""
    try:
        response = client.table("users").select("*").eq("email", email).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "obtener usuario por email")


def obtener_usuarios(
    client: Client,
    saltar: int = 0,
    limite: int = 100
) -> List[Dict[str, Any]]:
    """Obtiene lista de usuarios con paginación"""
    try:
        response = (
            client.table("users")
            .select("*")
            .range(saltar, saltar + limite - 1)
            .execute()
        )
        return response.data
    except Exception as e:
        handle_supabase_error(e, "obtener usuarios")


def crear_usuario(client: Client, usuario: UserCreate) -> Dict[str, Any]:
    """
    Crea un nuevo usuario en la tabla users.
    NOTA: Para crear usuarios con autenticación, usar Supabase Auth (routes/auth.py)
    Esta función es principalmente para migración o sincronización.
    """
    try:
        user_data = {
            "nombre": usuario.nombre_U,
            "email": usuario.email_U,
            "hashed_password": "",  # Supabase Auth maneja contraseñas
            "es_admin": False
        }
        
        response = client.table("users").insert(user_data).execute()
        return response.data[0]
    except Exception as e:
        handle_supabase_error(e, "crear usuario")


def actualizar_usuario(
    client: Client,
    id_usuario: str,
    actualizacion_usuario: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """Actualiza un usuario existente"""
    try:
        # Remover campos que no deben actualizarse directamente
        campos_prohibidos = ["id", "created_at", "hashed_password"]
        datos_limpios = {
            k: v for k, v in actualizacion_usuario.items()
            if k not in campos_prohibidos and v is not None
        }
        
        if not datos_limpios:
            return obtener_usuario(client, id_usuario)
        
        response = (
            client.table("users")
            .update(datos_limpios)
            .eq("id", id_usuario)
            .execute()
        )
        
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "actualizar usuario")


def eliminar_usuario(client: Client, id_usuario: str) -> bool:
    """Elimina un usuario (CASCADE eliminará hábitos relacionados)"""
    try:
        response = client.table("users").delete().eq("id", id_usuario).execute()
        return len(response.data) > 0
    except Exception as e:
        handle_supabase_error(e, "eliminar usuario")


def hacer_admin(client: Client, id_usuario: str) -> Optional[Dict[str, Any]]:
    """Convierte a un usuario en administrador"""
    try:
        response = (
            client.table("users")
            .update({"es_admin": True})
            .eq("id", id_usuario)
            .execute()
        )
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "hacer admin")


def quitar_admin(client: Client, id_usuario: str) -> Optional[Dict[str, Any]]:
    """Quita privilegios de administrador a un usuario"""
    try:
        response = (
            client.table("users")
            .update({"es_admin": False})
            .eq("id", id_usuario)
            .execute()
        )
        return response.data[0] if response.data else None
    except Exception as e:
        handle_supabase_error(e, "quitar admin")


# NOTA: Las funciones de hash de contraseñas ya no son necesarias
# Supabase Auth maneja toda la autenticación y hashing automáticamente
