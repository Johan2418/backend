from datetime import time
from typing import List, Optional
from supabase import Client
from app.core.supabase_client import handle_supabase_error
from app.schemas.recordatorio_supabase import RecordatorioCreate

TABLE = "recordatorio"

# ==============================
# Helpers
# ==============================

def _fetch_recordatorio(client: Client, id_recordatorio: int) -> Optional[dict]:
    resp = client.table(TABLE).select("*").eq("id", id_recordatorio).maybe_single().execute()
    return resp.data if resp.data else None

# ==============================
# CRUD Recordatorio
# ==============================

def crear_recordatorio(client: Client, recordatorio: RecordatorioCreate) -> dict:
    try:
        insert_data = {
            "habito_id": recordatorio.habito_id,
            "hora": recordatorio.hora.isoformat(),
            "dias_semana": recordatorio.dias_semana or ['L','M','X','J','V','S','D'],
            "activo": recordatorio.activo,
            "mensaje": recordatorio.mensaje
        }
        resp = client.table(TABLE).insert(insert_data).select("*").execute()
        return resp.data[0]
    except Exception as e:
        handle_supabase_error(e, "crear recordatorio")


def obtener_recordatorio(client: Client, id_recordatorio: int) -> Optional[dict]:
    try:
        return _fetch_recordatorio(client, id_recordatorio)
    except Exception as e:
        handle_supabase_error(e, "obtener recordatorio")


def obtener_recordatorios(client: Client, saltar: int = 0, limite: int = 100) -> List[dict]:
    try:
        resp = client.table(TABLE).select("*").order("created_at", desc=True).range(saltar, saltar + limite - 1).execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "listar recordatorios")


def obtener_recordatorios_por_habito(client: Client, habito_id: int) -> List[dict]:
    try:
        resp = client.table(TABLE).select("*").eq("habito_id", habito_id).order("hora").execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "recordatorios por hábito")


def obtener_recordatorios_activos(client: Client) -> List[dict]:
    try:
        resp = client.table(TABLE).select("*").eq("activo", True).order("hora").execute()
        return resp.data or []
    except Exception as e:
        handle_supabase_error(e, "recordatorios activos")


def actualizar_recordatorio(client: Client, id_recordatorio: int, cambios: dict) -> Optional[dict]:
    try:
        if not cambios:
            return obtener_recordatorio(client, id_recordatorio)
        # Convertir hora a string si existe
        if "hora" in cambios and isinstance(cambios["hora"], time):
            cambios["hora"] = cambios["hora"].isoformat()
        resp = client.table(TABLE).update(cambios).eq("id", id_recordatorio).select("*").execute()
        return resp.data[0] if resp.data else None
    except Exception as e:
        handle_supabase_error(e, "actualizar recordatorio")


def activar_recordatorio(client: Client, id_recordatorio: int) -> Optional[dict]:
    return actualizar_recordatorio(client, id_recordatorio, {"activo": True})


def desactivar_recordatorio(client: Client, id_recordatorio: int) -> Optional[dict]:
    return actualizar_recordatorio(client, id_recordatorio, {"activo": False})


def eliminar_recordatorio(client: Client, id_recordatorio: int) -> bool:
    try:
        prev = _fetch_recordatorio(client, id_recordatorio)
        if not prev:
            return False
        client.table(TABLE).delete().eq("id", id_recordatorio).execute()
        return True
    except Exception as e:
        handle_supabase_error(e, "eliminar recordatorio")
