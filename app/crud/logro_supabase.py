from typing import List, Optional
from supabase import Client
from app.core.supabase_client import handle_supabase_error

TABLE = "logro"

# ==============================
# Helpers
# ==============================

def _fetch_logro(client: Client, id_logro: int) -> Optional[dict]:
    resp = client.table(TABLE).select("*").eq("id", id_logro).maybe_single().execute()
    return resp.data if resp.data else None

# ==============================
# CRUD Logro (Solo lectura mayormente)
# ==============================

def obtener_logro(client: Client, id_logro: int) -> Optional[dict]:
    try:
        return _fetch_logro(client, id_logro)
    except Exception as e:
        handle_supabase_error(e, "obtener logro")


def obtener_logros(client: Client, saltar: int = 0, limite: int = 100) -> List[dict]:
    """Lista todos los logros disponibles (público según RLS)."""
    try:
        resp = client.table(TABLE).select("*").order("id").range(saltar, saltar + limite - 1).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "listar logros")


def obtener_logros_por_tipo(client: Client, tipo: str) -> List[dict]:
    """Filtra logros por tipo (racha, total, especial)."""
    try:
        resp = client.table(TABLE).select("*").eq("tipo", tipo).order("criterio_valor").execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "logros por tipo")
