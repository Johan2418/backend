"""
Rutas de Autenticación con Supabase Auth
Reemplaza el sistema de login/register manual con Supabase Auth
"""
from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from app.core.supabase_client import get_supabase_client, get_supabase_admin_client
from app.schemas.auth import LoginRequest, RegisterRequest
from typing import Dict, Any
from gotrue.errors import AuthApiError, AuthRetryableError

router = APIRouter(
    tags=["Autenticación"],
    responses={404: {"description": "No encontrado"}}
)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    client: Client = Depends(get_supabase_client)
) -> Dict[str, Any]:
    """
    Registra un nuevo usuario usando Supabase Auth.
    
    - Crea el usuario en auth.users (manejo automático de Supabase)
    - Crea el registro complementario en la tabla users
    - Retorna el token JWT y datos del usuario
    """
    try:
        # Registrar usuario con Supabase Auth
        auth_response = client.auth.sign_up({
            "email": request.email,
            "password": request.contrasenia,
            "options": {
                "data": {
                    "nombre": request.nombre
                }
            }
        })
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Error al crear usuario"
            )
        
        user_auth = auth_response.user
        
        # Crear registro complementario en tabla users usando admin client
        # IMPORTANTE: Usamos service_role_key para bypasear RLS durante registro
        admin_client = get_supabase_admin_client()
        
        user_data = {
            "id": str(user_auth.id),
            "nombre": request.nombre,
            "email": request.email,
            "hashed_password": "",  # Supabase maneja las contraseñas en auth.users
            "activo": True
        }
        
        users_response = admin_client.table("users").insert(user_data).execute()
        
        return {
            "access_token": auth_response.session.access_token if auth_response.session else None,
            "refresh_token": auth_response.session.refresh_token if auth_response.session else None,
            "token_type": "bearer",
            "user": {
                "id": str(user_auth.id),
                "email": user_auth.email,
                "nombre": request.nombre
            },
            "message": "Usuario registrado exitosamente. Por favor verifica tu email."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_message = str(e)
        traceback_str = traceback.format_exc()
        
        print(f"❌ Error en registro: {error_message}")
        print(f"Traceback: {traceback_str}")
        
        if "already registered" in error_message.lower() or "duplicate" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El email ya está registrado"
            )
        
        # Verificar si es error de inserción en tabla users (usuario ya existe en auth pero no en tabla)
        if "duplicate key" in error_message.lower() or "unique constraint" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El usuario ya existe"
            )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al registrar usuario: {error_message}"
        )


@router.post("/login")
async def login(
    request: LoginRequest,
    client: Client = Depends(get_supabase_client)
) -> Dict[str, Any]:
    """
    Inicia sesión con Supabase Auth.
    
    - Autentica con email y contraseña
    - Retorna JWT token (access_token y refresh_token)
    - Retorna datos del usuario desde tabla users
    """
    try:
        # Autenticar con Supabase Auth
        auth_response = client.auth.sign_in_with_password({
            "email": request.email,
            "password": request.contrasenia
        })
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Correo o contraseña incorrectos",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Por favor verifica tu email antes de iniciar sesión",
            )
        
        user_auth = auth_response.user
        
        # Obtener datos adicionales de la tabla users
        users_response = client.table("users").select("*").eq("id", str(user_auth.id)).execute()
        
        user_data = users_response.data[0] if users_response.data else {
            "id": str(user_auth.id),
            "email": user_auth.email,
            "nombre": user_auth.email.split("@")[0],
            "activo": True
        }
        
        return {
            "access_token": auth_response.session.access_token,
            "refresh_token": auth_response.session.refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user_data.get("id"),
                "email": user_data.get("email"),
                "nombre": user_data.get("nombre"),
                "activo": user_data.get("activo", True),
                "onboarding_completado": user_data.get("onboarding_completado", False)
            }
        }
        
    except HTTPException:
        raise
    except AuthApiError as e:
        # Errores específicos de Supabase Auth
        error_message = str(e)
        
        print(f"❌ Error de autenticación: {error_message}")
        
        if "email not confirmed" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Por favor verifica tu email antes de iniciar sesión. Revisa tu bandeja de entrada."
            )
        
        if "invalid" in error_message.lower() or "credentials" in error_message.lower() or "wrong" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Correo o contraseña incorrectos",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error de autenticación",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except AuthRetryableError as e:
        # Error de conectividad/DNS temporal contra Supabase
        error_message = str(e)
        print(f"⚠️ AuthRetryableError (Supabase temporal): {error_message}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Servicio de autenticación temporalmente no disponible. Intenta nuevamente en unos segundos."
        )
    except Exception as e:
        import traceback
        error_message = str(e)
        traceback_str = traceback.format_exc()
        
        print(f"❌ Error inesperado en login: {error_message}")
        print(f"Traceback: {traceback_str}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al iniciar sesión: {error_message}"
        )


@router.post("/logout")
async def logout(client: Client = Depends(get_supabase_client)) -> Dict[str, str]:
    """
    Cierra sesión del usuario actual (invalida el token).
    """
    try:
        client.auth.sign_out()
        return {"message": "Sesión cerrada exitosamente"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al cerrar sesión: {str(e)}"
        )


@router.post("/refresh")
async def refresh_token(
    refresh_token: str,
    client: Client = Depends(get_supabase_client)
) -> Dict[str, Any]:
    """
    Refresca el access token usando el refresh token.
    """
    try:
        auth_response = client.auth.refresh_session(refresh_token)
        
        if not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token inválido"
            )
        
        return {
            "access_token": auth_response.session.access_token,
            "refresh_token": auth_response.session.refresh_token,
            "token_type": "bearer"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Error al refrescar token: {str(e)}"
        )
