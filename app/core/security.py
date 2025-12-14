"""
Autenticación y Seguridad con Supabase Auth
Reemplaza el sistema JWT manual con Supabase Auth integrado
"""
from fastapi import HTTPException, status, Depends, Header
from typing import Optional
from supabase import Client
from app.core.supabase_client import get_supabase_client, get_supabase_admin_client


async def get_current_user(
    authorization: Optional[str] = Header(None),
    client: Client = Depends(get_supabase_client)
):
    """
    Dependency para obtener el usuario actual desde el token JWT de Supabase.
    Reemplaza obtener_usuario_actual() que usaba python-jose.
    
    El token debe venir en el header: Authorization: Bearer <token>
    """
    print(f"🔍 DEBUG get_current_user - Authorization header: {authorization[:50] if authorization else 'None'}...")
    if not authorization:
        print("❌ No authorization header provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No se proporcionó token de autenticación",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # Extraer el token del header "Bearer <token>"
        scheme, token = authorization.split()
        print(f"🔍 DEBUG - Scheme: {scheme}, Token prefix: {token[:20]}...")
        if scheme.lower() != "bearer":
            print(f"❌ Invalid scheme: {scheme}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Esquema de autenticación inválido",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except ValueError as e:
        print(f"❌ ValueError parsing authorization: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato de token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # Verificar el token con Supabase
        print(f"🔍 DEBUG - Validating token with Supabase...")
        user_response = client.auth.get_user(token)
        
        if not user_response or not user_response.user:
            print(f"❌ Token validation failed: no user returned")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido o expirado",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Obtener datos adicionales del usuario desde la tabla users
        user_auth = user_response.user
        print(f"✅ Token valid for user: {user_auth.id}")
        
        # Usar admin client para bypass RLS en consulta de usuario
        admin_client = get_supabase_admin_client()
        users_response = admin_client.table("users").select("*").eq("id", str(user_auth.id)).execute()
        
        if not users_response.data or len(users_response.data) == 0:
            print(f"⚠️ User {user_auth.id} not found in users table, creating...")
            # Si no existe en users, crear registro complementario con nuevos campos
            user_data = {
                "id": str(user_auth.id),
                "email": user_auth.email,
                "nombre": user_auth.user_metadata.get("nombre", user_auth.email.split("@")[0]),
                "activo": True,
                "onboarding_completado": False,
                "hora_dormir": None,
                "hora_levantar": None,
                "objetivos": []
            }
            insert_response = admin_client.table("users").insert(user_data).execute()
            print(f"✅ User created in table")
            return insert_response.data[0]
        
        user_data = users_response.data[0]
        print(f"✅ User found in table: {user_data.get('email')}")
        print(f"🆔 User ID type: {type(user_data.get('id'))}, Value: {user_data.get('id')}")
        return user_data
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"❌ Exception in get_current_user: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Error al validar token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_admin_user(
    current_user: dict = Depends(get_current_user)
):
    """
    Dependency para verificar que el usuario actual es administrador.
    """
    if not current_user.get("es_admin", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos de administrador"
        )
    return current_user


async def verify_token(token: str, client: Client = Depends(get_supabase_client)) -> dict:
    """
    Verifica un token JWT de Supabase y retorna los datos del usuario.
    Útil para operaciones donde se necesita verificar el token sin dependency injection.
    """
    try:
        user_response = client.auth.get_user(token)
        if not user_response or not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido"
            )
        return user_response.user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Error al verificar token: {str(e)}"
        )
