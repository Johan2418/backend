from typing import List, Optional
from supabase import Client
from app.core.supabase_client import handle_supabase_error
from app.schemas.user_logro_supabase import UserLogroCreate

TABLE = "user_logro"

# ==============================
# Helpers
# ==============================

def _fetch_user_logro(client: Client, id_user_logro: int) -> Optional[dict]:
    resp = client.table(TABLE).select("*").eq("id", id_user_logro).maybe_single().execute()
    return resp.data if resp.data else None

def _fetch_user_logro_especifico(client: Client, user_id: str, logro_id: int) -> Optional[dict]:
    resp = client.table(TABLE).select("*").eq("user_id", user_id).eq("logro_id", logro_id).maybe_single().execute()
    return resp.data if resp.data else None

# ==============================
# CRUD UserLogro
# ==============================

def crear_user_logro(client: Client, user_logro: UserLogroCreate, user_id: str) -> dict:
    """Asigna un logro al usuario (evita duplicados)."""
    try:
        existente = _fetch_user_logro_especifico(client, user_id, user_logro.logro_id)
        if existente:
            return existente  # Ya tiene el logro
        
        insert_data = {
            "user_id": user_id,
            "logro_id": user_logro.logro_id,
            "habito_id": user_logro.habito_id
        }
        resp = client.table(TABLE).insert(insert_data).select("*").execute()
        return resp.data[0]
    except Exception as e:
        handle_supabase_error(e, "crear user_logro")


def obtener_user_logro(client: Client, id_user_logro: int) -> Optional[dict]:
    try:
        return _fetch_user_logro(client, id_user_logro)
    except Exception as e:
        handle_supabase_error(e, "obtener user_logro")


def obtener_user_logros(client: Client, saltar: int = 0, limite: int = 100) -> List[dict]:
    try:
        resp = client.table(TABLE).select("*").order("fecha_obtencion", desc=True).range(saltar, saltar + limite - 1).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "listar user_logros")


def obtener_logros_por_usuario(client: Client, user_id: str) -> List[dict]:
    """Devuelve todos los logros obtenidos por el usuario."""
    try:
        resp = client.table(TABLE).select("*").eq("user_id", user_id).order("fecha_obtencion", desc=True).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "logros por usuario")


def obtener_usuarios_por_logro(client: Client, logro_id: int) -> List[dict]:
    """Devuelve todos los usuarios que tienen este logro."""
    try:
        resp = client.table(TABLE).select("*").eq("logro_id", logro_id).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "usuarios por logro")


def eliminar_user_logro(client: Client, id_user_logro: int) -> bool:
    try:
        prev = _fetch_user_logro(client, id_user_logro)
        if not prev:
            return False
        client.table(TABLE).delete().eq("id", id_user_logro).execute()
        return True
    except Exception as e:
        handle_supabase_error(e, "eliminar user_logro")


def eliminar_user_logro_especifico(client: Client, user_id: str, logro_id: int) -> bool:
    try:
        prev = _fetch_user_logro_especifico(client, user_id, logro_id)
        if not prev:
            return False
        client.table(TABLE).delete().eq("user_id", user_id).eq("logro_id", logro_id).execute()
        return True
    except Exception as e:
        handle_supabase_error(e, "eliminar user_logro específico")
